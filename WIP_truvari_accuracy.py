import subprocess
import os
import sys
import argparse
import csv
import json

# Example: python WIP_truvari_accuracy.py -i test_vcfs/ -o benchmark_accuracy.csv -r /home/brendonleah/data/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna -t /home/brendonleah/data/HG002_GRCh38_v5.0q_chr20.vcf.gz -b /home/brendonleah/data/HG002_GRCh38_v5.0q_chr20.benchmark.bed
# Function to parse command-line arguments
def check_arg(args=None):
    parser = argparse.ArgumentParser(
        description="Benchmark specified vcf files using truvari."
    )
    parser.add_argument(
        "-i", "--input",
        help="Location of input vcf files",
        required=True
    )
    parser.add_argument(
        "-o", "--output",
        help="Output CSV file for accuracy results",
        required=True
    )
    parser.add_argument(
        "-r", "--reference",
        help="Reference genome FASTA file",
        required=True
    )
    parser.add_argument(
        "-t", "--truth",
        help="Truth vcf file",
        required=True
    )
    parser.add_argument(
        "-b", "--bed",
        help="Benchmark bed file",
        required=True
    )
    return parser.parse_args(args)

# Retrieve command-line arguments
arguments = check_arg(sys.argv[1:])
infile = arguments.input
outfile = arguments.output  
reference = arguments.reference # /home/brendonleah/data/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna
truth_vcf = arguments.truth # /home/brendonleah/data/HG002_GRCh38_v5.0q_chr20.vcf.gz
bench_bed = arguments.bed # /home/brendonleah/data/HG002_GRCh38_v5.0q_chr20.benchmark.bed

# Extract the current filename
filename = os.path.splitext(os.path.basename(infile))[0] # e.g. manta_25pct.vcf
# Get tool and subsample fraction
tool_frac = filename.split('.') # e.g. manta_25pct

# Create a new directory for truvari results if it does not exist
if not os.path.isdir('results/truvari/'):
    os.makedirs('results/truvari/')

# Run truvari on input vcf: 
subprocess.run(['truvari', 'bench', '-b', truth_vcf, '-c', infile, '-f', reference, '--includebed', bench_bed, '-o', f'results/truvari/{tool_frac[0]}/', '--passonly', '-r', '2000', '-C', '5000', '-P', '0', '-p', '0.5', '--dup-to-ins', '--typeignore'])

# Read in stats from truvari output "summary.json"
with open(f"results/truvari/{tool_frac[0]}/summary.json", "r", encoding="utf-8") as file:
    data = json.load(file)
    precision = data['precision']
    recall = data['recall']
    f1 = data['f1']

# Write stats to CSV outfile
write_header = (
    not os.path.exists(outfile) or os.path.getsize(outfile) == 0)

with open(outfile, "a", newline="") as csvfile:
    writer = csv.writer(csvfile)

    if write_header:
        writer.writerow([
            "input", "precision", "recall", "f1"
        ])
        
    writer.writerow([
        tool_frac[0], precision, recall, f1
    ]) 