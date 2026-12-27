#!/bin/bash

URL="https://42.fr"
DEPTH=1
PATH_DIR="42data"

if [ ! -x "./spider" ]; then
    echo "Error: spider executable not found in the current directory."
    exit 1
fi

mkdir -p "$PATH_DIR"

./spider "$URL" -l "$DEPTH" -p "$PATH_DIR" -r