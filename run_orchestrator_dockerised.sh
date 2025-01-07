#!/bin/bash

# Build the Docker image
docker build -t orchestrator .

# Run the container in detached mode
docker run -d --name orchestrator-container -p 8000:8000 orchestrator
