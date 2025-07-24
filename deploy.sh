#!/bin/bash
set -e

cd /root/projects/hamqadam-bot
git pull origin main

docker stop hamqadam-bot || true
docker rm hamqadam-bot || true
docker rmi hamqadam-bot || true
docker build -t hamqadam-bot .
docker run -d --name hamqadam-bot  --network hamqadam-network hamqadam-bot