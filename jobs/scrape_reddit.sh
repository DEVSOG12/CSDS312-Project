#!/bin/bash
#SBATCH --job-name=reddit_scrape
#SBATCH --output=logs/scrape_%j.out
#SBATCH --error=logs/scrape_%j.err
#SBATCH --account=csds312
#SBATCH --partition=markov_cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=02:00:00

echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Started: $(date)"

module load Python/3.11.3-GCCcore-12.3.0

cd $SLURM_SUBMIT_DIR/..

pip3 install --user -q requests

mkdir -p data/raw logs

python3 scraper/reddit_scraper.py

echo "Finished: $(date)"
