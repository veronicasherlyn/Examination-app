import ollama
convo = []

def stream_response(prompt):
    convo.append({'role':'user','content': prompt})
    response = ''
    stream = ollama.chat(model='llama3.2', messages=convo, stream=True)
    for chunk in stream:
        response += chunk['message']['content']
        print(chunk['message']['content'], end='', flush=True)
    convo.append({'role':'assistant', 'content': response})
    return response