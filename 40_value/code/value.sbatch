#!/bin/bash
#SBATCH -J servers_value
#SBATCH -c 1
#SBATCH --mem=2G
#SBATCH -t 240
#SBATCH -o /home/baspring/projects/independent/cheap_servers/.temp/slurm/value_%j.out
cd /home/baspring/projects/independent/cheap_servers
python3 -I 40_value/code/qwen_value.py
python3 -I 30_site/code/build.py
bash 30_site/code/publish.sh
