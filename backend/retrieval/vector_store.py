"""
This module is responsible to store in the vector the embedded text
It orchestrates the whole vector store pipeline.
It initializes the loader instance which is responsible to ingest the file. 
Then it uses a text splitter object which is responsible to create the chunks
An embeddings model is being created which creates the token representation of the text and then the tokens are being stored by using
the store method from vector store
"""

import chromadb
from chromadb.errors import ChromaError, InvalidArgumentError
import hashlib
from backend.ingestion.loaders import Loaders
from backend.ingestion.embeddings import Embeddings
from backend.ingestion.text_splitter import TextSplitter
import math
class VectorStore:
    def __init__(self,chunk_size: int = 1000,chunk_overlap:int = 200, batch_size=100,persist_directory: str = "./chroma_db",):
        """Load document to get used as a parameter while initializing Loaders module, text/chunk_size/chunk_overlap will be used when
           text_splitter module will be initialized and chunks/batch_size to initialize embeddings
        """

        
        #initialize the objects
        """The objects inside their class's constructor contain proper error handling for the initialized arguments"""


        self.loader = Loaders()
        #validate string init args
        VectorStore._validate_arguments(self.persist_directory)

        #use _validate_numerical_arguments(args) to raise TypeError or ValueError for not acceptable numerical values (int or float)
        VectorStore._validate_numerical_arguments(self.chunk_size ,self.chunk_overlap, self.batch_size)

        self.text_splitter = TextSplitter()
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.batch_size = batch_size
        self.persist_directory = persist_directory
        self.emb = Embeddings()

        try:
         self.chroma_client = chromadb.Client()
         self.collection = self.chroma_client.create_collection(name="dev_dubby_collection")

        except Exception as e:
            raise ChromaError('Cannot initialize chroma client') from e

        
     
    @staticmethod
    def _validate_arguments(*args: str) -> None:
     """Raise Value error if argument is not string. Accepts dynamic number of arguments
        Args: 
             Dynamic strings

        Returns:
                None
        Raises:
                ValueError if document path is missing
                       

     """
     for arg in args:
        if not isinstance(arg, str) or not arg.strip() or arg is None:
            raise ValueError(f"Invalid data. Please provide a clear string without whitespaces: {arg!r}")

    @staticmethod
    def _validate_numerical_arguments(*args:str)->None:
        """
           Raise 
                TypeError if arguments are not int or float
                ValueError if values are None, finite or negative
        """

        for arg in args:

            if not math.isfinite(arg):
                raise ValueError(f"{arg} must be a valid finite number")
            elif arg is None:
                raise ValueError(f'{arg} cannot be empty')
            
            if not isinstance(arg, int) or not isinstance(arg,float):
                raise TypeError('Argument must a numerical int or float')
            
    
    
    
    @staticmethod
    def _generate_chunk_id(document_path: str, chunk_index: int) -> str:
        """Creates a deterministic SHA-256 ID based on document path and chunk index.

         Args:
               document_path -> str
               chunk_index -> str
         Returns:
                 chunk_id -> str
         Raises:
                ValueError comes from _validate_arguments
                ValueError or TypeError comes from _validate_numerical_arguments(*args:str)
        """
        #raise a ValueError if document_path is not a valid string
        VectorStore._validate_arguments(document_path)

        #raise valueerror if chunk_index is not a finite, valid int 
        #raise TypeError if chunk_index has not been provided
        VectorStore._validate_numerical_arguments(chunk_index)

        try:
         raw_id = f"{document_path}::chunk_{chunk_index}"
         return hashlib.sha256(raw_id.encode("utf-8")).hexdigest()    
        except Exception as e:
            raise ValueError('Cannot generate hashed id:{e}') from e
    

    def store_in_vector_db(self,document:str)->None:
           """Stores the loaded document into the vector database
              
              Args:
                   document -> str (document's path)

              Returns:
                      None
              
              Raises:
                     ValueError comes from _validate_arguments
           
           """

           #raise a value error if document hasn't been provided
           VectorStore._validate_arguments(document)
           
           #load document
           text = self.loader.load_documents(document=document)

           #split text
           chunks = self.text_splitter.split_text(text,self.chunk_size,self.chunk_overlap)
           if not chunks:
                return
           
           #create a unique id
           ids = [
            self._generate_chunk_id(document, i)
            for i in range(len(chunks))
        ]

           try:
            #transform text into an embeddings representation
                embs = self.emb.create_embeddings(chunks)
                    #add the embeddings into the collection
                self.collection.upsert(ids= ids,
                    embeddings=embs,
                    documents=chunks,
                    metadatas=[
                {"source": document, "chunk_index": i}
                        for i in range(len(chunks))])
            
           except InvalidArgumentError as e:
                raise ValueError(f"Invalid data format or embedding dimensions for ChromaDB: {e}") from e
           except ChromaError as e:
                raise RuntimeError(f"Failed to store document '{document}' in vector database: {e}") from e















