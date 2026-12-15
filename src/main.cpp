#include <iostream>
#include <cstdlib>
#include "anthropic_client.hpp"

int main() {
    // Retrieve API key from environment variable
    const char* env_api_key = std::getenv("ANTHROPIC_API_KEY");
    if (!env_api_key) {
        std::cerr << "Error: ANTHROPIC_API_KEY environment variable is not set." << std::endl;
        std::cerr << "Please set it using: export ANTHROPIC_API_KEY=\"your-api-key\"" << std::endl;
        return 1;
    }

    try {
        AnthropicClient client(env_api_key);

        std::string model = "claude-3-5-sonnet-20241022";
        std::string prompt = "Explain quantum computing in one concise paragraph.";

        std::cout << "Sending request to Anthropic (" << model << ")...\n";
        std::cout << "Prompt: " << prompt << "\n\n";

        std::string response = client.sendMessage(model, prompt, 512, 0.7);

        std::cout << "Response:\n" << response << std::endl;

    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }

    return 0;
}
