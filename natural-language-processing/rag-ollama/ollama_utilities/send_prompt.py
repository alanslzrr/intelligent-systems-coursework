import requests
import json

def get_response(url, headers, payload):

    response = requests.post(url, headers=headers, data=json.dumps(payload))
    response.raise_for_status()
    return response

def get_message(response):
    output = ""
    for line in response.iter_lines():
        body = json.loads(line)
        if "error" in body:
            raise Exception(body["error"])

        if body.get("done") is False:
            message = body.get("message", "")
            content = message.get("content", "")
            output += content

        if body.get("done", False):
            message["content"] = output
            return message


def chat_with_tools(url, headers, payload, tools_schema, available_tools):
    payload["tools"] = tools_schema
    payload["stream"] = False

    resp = requests.post(url, headers=headers, data=json.dumps(payload))
    resp.raise_for_status()
    body = resp.json()
    message = body.get("message", {})

    tool_calls = message.get("tool_calls")
    if not tool_calls:
        return message

    payload["messages"].append(message)

    for call in tool_calls:
        fn_name = call["function"]["name"]
        fn_args = call["function"]["arguments"]
        fn = available_tools.get(fn_name)
        result = fn(**fn_args) if fn else f"Unknown tool: {fn_name}"
        payload["messages"].append({
            "role": "tool",
            "tool_name": fn_name,
            "content": str(result),
        })

    follow_up = requests.post(url, headers=headers, data=json.dumps(payload))
    follow_up.raise_for_status()
    return follow_up.json().get("message", {})