#!/bin/bash

# Ollamaサーバーの起動を待つ
echo "Waiting for Ollama server to start..."
while ! ollama list >/dev/null 2>&1; do
    echo "Ollama server not ready, waiting..."
    sleep 5
done

echo "Ollama server is ready!"

# llama3.2:3bモデルが既にインストールされているかチェック
if ollama list | grep -q "llama3.2:3b"; then
    echo "llama3.2:3b model is already installed"
else
    echo "Pulling llama3.2:3b model..."
    ollama pull llama3.2:3b
    echo "Model setup complete!"
fi