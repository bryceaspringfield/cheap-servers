#!/bin/bash
#SBATCH -J servers_test
#SBATCH -c 1
#SBATCH --mem=2G
#SBATCH -t 10
#SBATCH --constraint=rocky8
#SBATCH -o /home/baspring/projects/independent/cheap_servers/.temp/slurm/test_%j.out
cd /home/baspring/projects/independent/cheap_servers && /home/baspring/.conda/envs/browser/bin/python -I 30_site/code/test_page.py .temp/test
