import os
import json
from typing import Optional, Dict, Any, Union, List
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def get_openai_response(
    user_prompt: str,
    system_prompt: str = "You are an expert in Philippine Succession Law. You are also a helpful assistant.",
    model: str = "gpt-4.1",
    output_format: str = "text",
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
) -> Union[str, Dict[Any, Any]]:
    """
    Convenience function to call OpenAI API for inference.

    Args:
        user_prompt (str): The user's input prompt
        system_prompt (str): The system prompt to set context. Defaults to "You are a helpful assistant."
        model (str): The OpenAI model to use. Defaults to "gpt-4o-mini"
        output_format (str): Output format - "text" or "json". Defaults to "text"
        temperature (float): Controls randomness (0.0 to 2.0). Defaults to 0.7
        max_tokens (int, optional): Maximum number of tokens in the response

    Returns:
        Union[str, Dict[Any, Any]]: Text response if output_format="text",
                                   JSON object if output_format="json"

    Raises:
        ValueError: If output_format is not "text" or "json"
        Exception: If OpenAI API call fails
    """

    if output_format not in ["text", "json"]:
        raise ValueError("output_format must be either 'text' or 'json'")

    try:
        # Prepare messages
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        # Prepare request parameters
        request_params = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
        }

        # Add max_tokens if specified
        if max_tokens is not None:
            request_params["max_tokens"] = max_tokens

        # Add response format for JSON output
        if output_format == "json":
            request_params["response_format"] = {"type": "json_object"}
            # Ensure system prompt mentions JSON for better results
            if "json" not in system_prompt.lower():
                messages[0]["content"] += " Please respond with valid JSON."

        # Make the API call
        response = client.chat.completions.create(**request_params)

        # Extract the response content
        content = response.choices[0].message.content

        if output_format == "json":
            try:
                # Parse JSON response
                return json.loads(content)
            except json.JSONDecodeError as e:
                raise Exception(
                    f"Failed to parse JSON response: {e}. Raw response: {content}"
                )
        else:
            return content

    except Exception as e:
        # Log the error and re-raise
        print(f"OpenAI API call failed: {str(e)}")
        raise Exception(f"OpenAI API call failed: {str(e)}")


def get_openai_response_vision(
    text_prompt: str,
    base64_images: List[str],
    system_prompt: str = "You are an expert at reading and transcribing documents accurately.",
    model: str = "gpt-4o",
    image_detail: str = "high",
) -> str:
    """
    Convenience function to call OpenAI Vision API for image analysis.

    Args:
        text_prompt (str): The text prompt describing what to do with the images
        base64_images (List[str]): List of base64 encoded images
        system_prompt (str): The system prompt to set context
        model (str): The OpenAI model to use. Defaults to "gpt-4o"
        temperature (float): Controls randomness (0.0 to 2.0). Defaults to 0.1
        max_tokens (int, optional): Maximum number of tokens in the response
        image_detail (str): Image detail level - "low", "high", or "auto". Defaults to "high"

    Returns:
        str: Text response from the vision model

    Raises:
        Exception: If OpenAI API call fails
    """
    try:
        # Prepare messages
        messages = []

        # System message
        messages.append({"role": "system", "content": system_prompt})

        # User message with text and images
        content = [{"type": "text", "text": text_prompt}]

        # Add each image to the content
        for img_base64 in base64_images:
            content.append(
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{img_base64}",
                        "detail": image_detail,
                    },
                }
            )

        messages.append({"role": "user", "content": content})

        # Prepare request parameters
        request_params = {
            "model": model,
            "messages": messages,
        }

        # Make the API call
        response = client.chat.completions.create(**request_params)

        # Extract the response content
        content = response.choices[0].message.content
        return content

    except Exception as e:
        # Log the error and re-raise
        print(f"OpenAI Vision API call failed: {str(e)}")
        raise Exception(f"OpenAI Vision API call failed: {str(e)}")
