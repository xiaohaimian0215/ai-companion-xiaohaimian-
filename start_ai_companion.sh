
#!/bin/bash

cd /root

source /root/ai-companion-env/bin/activate

if [ -f ".env" ]; then

    export $(grep -v '^#' .env | xargs)

fi

python src/main.py

