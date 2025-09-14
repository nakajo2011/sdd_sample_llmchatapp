#!/bin/bash

# Ollamaサーバーの起動を待つ
echo "Waiting for Ollama server to start..."
while ! curl -f http://localhost:11434/api/tags >/dev/null 2>&1; do
    echo "Ollama server not ready, waiting..."
    sleep 5
done

echo "Ollama server is ready!"

# llama3.2:3bモデルをプル
echo "Pulling llama3.2:3b model..."
ollama pull llama3.2:3b

echo "Model setup complete!"