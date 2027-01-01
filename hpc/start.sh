#!/bin/bash
# The whole night with one command, in a terminal on a DTU login node:   bash hpc/start.sh
# It installs, asks you to sign in to Hugging Face once, then downloads and submits the jobs in the background. Log out when it says you can.
cd "$(dirname "$0")/.."; mkdir -p logs; type module >/dev/null 2>&1 || . /etc/profile
if [ -z "$BLOKK_DATA" ]; then for d in "$BLACKHOLE" /work3/$USER /work1/$USER; do [ -n "$d" ] && [ -d "$d" ] && [ -w "$d" ] && BLOKK_DATA="$d/blokk_data" && break; done; fi
export BLOKK_DATA="${BLOKK_DATA:-$HOME/blokk_data}"; mkdir -p "$BLOKK_DATA" || exit 1; echo "Data goes in $BLOKK_DATA"; getquota_zhome.sh 2>/dev/null
bash hpc/setup.sh env || { echo "STOPPED: the installation failed, see above."; exit 1; }
. hpc/where.sh
until python -c "from huggingface_hub import whoami; whoami()" >/dev/null 2>&1; do
  echo; echo "Sign in to Hugging Face. Paste your token (type Read) and press enter. Nothing shows while you paste."; read -rsp "Token: " T || exit 1; echo
  printf %s "$T" | python -c "import sys; from huggingface_hub import login; login(sys.stdin.read().strip(), add_to_git_credential=False)" 2>&1 | tail -1; unset T
done; echo "Signed in."
until python -c "from huggingface_hub import HfApi; HfApi().auth_check('atomscott/soccertrack-v2', repo_type='dataset')" 2>/dev/null; do read -p "This account cannot open the dataset yet. Accept the terms at https://huggingface.co/datasets/atomscott/soccertrack-v2 and press enter. " x || exit 1; done
setsid nohup bash -c 'bash hpc/setup.sh data && bash hpc/night.sh || echo "STOPPED: nothing was submitted"' > logs/start.log 2>&1 < /dev/null &
echo; echo "Started. You can log out now: the download and the jobs carry on without you."; echo "Later:  cat logs/start.log     and     bstat"
