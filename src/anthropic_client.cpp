#include "anthropic_client.hpp"
#include <curl/curl.h>
#include <nlohmann/json.hpp>
#include <stdexcept>
#include <iostream>

using json = nlohmann::json;

AnthropicClient::AnthropicClient(std::string api_key, 
                                 std::string api_version,
                                 std::string base_url)
    : api_key_(std::move(api_key)), 
      api_version_(std::move(api_version)), 
      base_url_(std::move(base_url)) {
    if (api_key_.empty()) {
        throw std::invalid_argument("Anthropic API key cannot be empty.");
    }
}

size_t AnthropicClient::writeCallback(void* contents, size_t size, size_t nmemb, void* userp) {
    auto* response_string = static_cast<std::string*>(userp);
    response_string->append(static_cast<char*>(contents), size * nmemb);
    return size * nmemb;
}

std::string AnthropicClient::sendMessage(const std::string& model, 
                                         const std::string& prompt, 
                                         int max_tokens, 
                                         std::optional<double> temperature) {
    CURL* curl = curl_easy_init();
    if (!curl) {
        throw std::runtime_error("Failed to initialize cURL.");
    }

    std::string response_string;

    try {
        // Construct JSON payload for Anthropic Messages API
        json payload = {
            {"model", model},
            {"max_tokens", max_tokens},
            {"messages", json::array({
                {
                    {"role", "user"},
                    {"content", prompt}
                }
            })}
        };

        if (temperature.has_value()) {
            payload["temperature"] = temperature.value();
        }

        std::string payload_str = payload.dump();

        // Set up headers
        struct curl_slist* headers = nullptr;
        headers = curl_slist_append(headers, "Content-Type: application/json");
        std::string x_api_key_header = "x-api-key: " + api_key_;
        headers = curl_slist_append(headers, x_api_key_header.c_str());
        std::string anthropic_version_header = "anthropic-version: " + api_version_;
        headers = curl_slist_append(headers, anthropic_version_header.c_str());

        // Configure cURL options
        curl_easy_setopt(curl, CURLOPT_URL, base_url_.c_str());
        curl_easy_setopt(curl, CURLOPT_POSTFIELDS, payload_str.c_str());
        curl_easy_setopt(curl, CURLOPT_HTTPHEADER, headers);
        curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, writeCallback);
        curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response_string);

        // Perform the request
        CURLcode res = curl_easy_perform(curl);
        
        long response_code = 0;
        curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &response_code);

        // Clean up headers and curl handle
        curl_slist_free_all(headers);
        curl_easy_cleanup(curl);

        if (res != CURLE_OK) {
            throw std::runtime_error(std::string("cURL request failed: ") + curl_easy_strerror(res));
        }

        // Parse response JSON
        auto response_json = json::parse(response_string);

        if (response_code != 200) {
            std::string error_msg = "API returned error code " + std::to_string(response_code);
            if (response_json.contains("error") && response_json["error"].contains("message")) {
                error_msg += ": " + response_json["error"]["message"].get<std::string>();
            }
            throw std::runtime_error(error_msg);
        }

        // Extract content from Anthropic response structure: content[0].text
        if (response_json.contains("content") && 
            response_json["content"].is_array() && 
            !response_json["content"].empty()) {
            
            auto first_content = response_json["content"][0];
            if (first_content.contains("text")) {
                return first_content["text"].get<std::string>();
            }
        }

        throw std::runtime_error("Unexpected JSON response structure from Anthropic API.");

    } catch (const std::exception& e) {
        curl_easy_cleanup(curl);
        throw;
    }
}
