#!/bin/bash
#SBATCH -J servers_refresh
#SBATCH -c 1
#SBATCH --mem=2G
#SBATCH -t 30
#SBATCH -o /home/baspring/projects/independent/cheap_servers/.temp/slurm/refresh_%j.out
R=/home/baspring/projects/independent/cheap_servers
cd $R
bash ~/.claude/skills/efficiency/autosub.sh --begin=now+2hours 30_site/code/refresh.sbatch || true
PATH=/home/baspring/.conda/envs/followup/bin:$PATH bash run_all.sh
bash 30_site/code/publish.sh
