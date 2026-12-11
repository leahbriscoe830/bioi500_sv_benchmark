import subprocess
import os
import sys
import argparse
import csv
import json

# Example: python truvari_accuracy.py -i test_vcfs/lumpy_25pct.vcf.gz -o benchmark_accuracy.csv -r data/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna -t data/HG002_GRCh38_v5.0q_chr20.vcf.gz -b data/HG002_GRCh38_v5.0q_chr20.benchmark.bed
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
reference = arguments.reference
truth_vcf = arguments.truth
bench_bed = arguments.bed


# Extract the current filename
filename = os.path.splitext(os.path.basename(infile))[0] # e.g. lumpy_25pct.vcf.gz
# Get tool and subsample fraction
tool_frac = filename.split('.') # e.g. lumpy_25pct, vcf, gz

# Create new directories for truvari results and indel VCFs if they do not exist
os.makedirs("results/truvari", exist_ok=True)
os.makedirs("indel_vcfs", exist_ok=True)

### COMPLETE ANALYSIS ###

# Run truvari on input VCF
subprocess.run(['truvari', 'bench', '-b', truth_vcf, '-c', infile, '-f', reference, '--includebed', bench_bed, 
                '-o', f'results/truvari/{tool_frac[0]}/', '--passonly', '-r', '2000', '-C', '5000', '-P', '0', '-p', '0.5', 
                '--dup-to-ins', '--typeignore'])

# Read in stats from truvari output "summary.json"
with open(f"results/truvari/{tool_frac[0]}/summary.json", "r", encoding="utf-8") as file:
    data = json.load(file)
    precision = data['precision']
    recall = data['recall']
    f1 = data['f1']

# Write complete stats to CSV outfile; create headers only if needed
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

### INDEL ANALYSIS ###

# Filter the truth set VCF for deletions/insertions only, if the files do not exist, index the new VCFs
if not os.path.exists('indel_vcfs/truth_file_DEL.vcf.gz') and not os.path.exists('indel_vcfs/truth_file_INS.vcf.gz'):
    subprocess.run(['bcftools', 'view', '-i', 'SVTYPE="DEL"', truth_vcf, '-Oz', '-o', 'indel_vcfs/truth_file_DEL.vcf.gz'])
    subprocess.run(['bcftools', 'view', '-i', 'SVTYPE="INS"', truth_vcf, '-Oz', '-o', 'indel_vcfs/truth_file_INS.vcf.gz'])

    subprocess.run(['tabix', '-p', 'vcf', 'indel_vcfs/truth_file_DEL.vcf.gz'])
    subprocess.run(['tabix', '-p', 'vcf', 'indel_vcfs/truth_file_INS.vcf.gz'])

# Only for 100pct VCFs
if tool_frac[0].endswith('100pct'):
    # Filter the caller VCF for deletions/insertions only; include tandem duplications in insertion VCF
    subprocess.run(['bcftools', 'view', '-i', 'SVTYPE="DEL"', infile, '-Oz', '-o', f'indel_vcfs/{tool_frac[0]}_DEL.vcf.gz'])
    subprocess.run(['bcftools', 'view', '-i', 'SVTYPE="INS" || SVTYPE="DUP" || SVTYPE="DUP:TANDEM"', infile, '-Oz', '-o', f'indel_vcfs/{tool_frac[0]}_INS.vcf.gz'])

    # Index the new indel VCFs
    subprocess.run(['tabix', '-p', 'vcf', f'indel_vcfs/{tool_frac[0]}_DEL.vcf.gz'])
    subprocess.run(['tabix', '-p', 'vcf', f'indel_vcfs/{tool_frac[0]}_INS.vcf.gz'])

    # Benchmark the DEL and INS VCFs against respective truth VCFs
    subprocess.run(['truvari', 'bench', '-b', 'indel_vcfs/truth_file_DEL.vcf.gz', '-c', f'indel_vcfs/{tool_frac[0]}_DEL.vcf.gz', 
                    '-f', reference, '--includebed', bench_bed, '-o', f'results/truvari/{tool_frac[0]}_DEL/', '--passonly', 
                    '-r', '2000', '-C', '5000', '-P', '0', '-p', '0.5'])
    
    subprocess.run(['truvari', 'bench', '-b', 'indel_vcfs/truth_file_INS.vcf.gz', '-c', f'indel_vcfs/{tool_frac[0]}_INS.vcf.gz', 
                    '-f', reference, '--includebed', bench_bed, '-o', f'results/truvari/{tool_frac[0]}_INS/', '--passonly', 
                    '-r', '2000', '-C', '5000', '-P', '0', '-p', '0.5', '--dup-to-ins', '--typeignore'])

    # Read in stats from DEL truvari output "summary.json"
    with open(f"results/truvari/{tool_frac[0]}_DEL/summary.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        del_precision = data['precision']
        del_recall = data['recall']
        del_f1 = data['f1']

    # Read in stats from INS truvari output "summary.json"
    with open(f"results/truvari/{tool_frac[0]}_INS/summary.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        ins_precision = data['precision']
        ins_recall = data['recall']
        ins_f1 = data['f1']

    # Write indel stats to CSV outfile; create headers only if needed
    write_header = (
        not os.path.exists('benchmark_indel.csv') or os.path.getsize('benchmark_indel.csv') == 0)

    with open('benchmark_indel.csv', "a", newline="") as csvfile:
        writer = csv.writer(csvfile)

        if write_header:
            writer.writerow([
                "tool", "variant", "precision", "recall", "f1"
            ])
            
        writer.writerow([
            tool_frac[0], 'DEL', del_precision, del_recall, del_f1
        ]) 

        writer.writerow([
            tool_frac[0], 'INS', ins_precision, ins_recall, ins_f1
        ]) 