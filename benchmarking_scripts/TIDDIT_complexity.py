import sys
import argparse
import os
import subprocess
import time
import csv

#example command:  python WIP_TIDDIT_complexity.py   -i /home/brendonleah/HG002.sorted_25pct.bam   -o benchmark.csv   -r /home/brendonleah/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna

# Function to parse command-line arguments
def check_arg(args=None):
    parser = argparse.ArgumentParser(
        description="Run TIDDIT and record runtime and peak memory in a CSV."
    )
    parser.add_argument(
        "-i", "--input",
        help="Input BAM/CRAM file",
        required=True
    )
    parser.add_argument(
        "-o", "--output",
        help="Output CSV file for benchmark results",
        required=True
    )
    parser.add_argument(
        "-r", "--reference",
        help="Reference genome FASTA file",
        required=True
    )
    return parser.parse_args(args)


# Retrieve command-line arguments
arguments = check_arg(sys.argv[1:])
infile = arguments.input
outfile = arguments.output
reference = arguments.reference

#making sure directory exists
os.makedirs("results/tiddit", exist_ok=True)
os.makedirs("test_vcfs", exist_ok=True)

# Get full name for each file (minus extension)
filename = os.path.splitext(os.path.basename(infile))[0]
frac = filename.split('_')

prefix = f"results/tiddit/tiddit_{frac[2]}"
time_output = "results/tiddit/tiddit_time.txt"

command = ["tiddit", "--sv", "--bam", infile, "--ref", reference, "-o", prefix]

start = time.perf_counter()

result = subprocess.run(
    ["/usr/bin/time", "-v", "-o", time_output] + command,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

print(result.stderr)

runtime = time.perf_counter() - start

# Extract peak memory from GNU time output
peak_memory = "NA"

with open(time_output, "r") as timefile:
    for line in timefile:
        if "Maximum resident set size (kbytes)" in line:
            peak_memory = round(
                int(line.split(":")[-1].strip()) / 1024, 2
            )

# Move the tiddit output vcf to the test_vcfs directory (prepare for accuracy pipeline)
subprocess.run(['mv', f'results/tiddit/tiddit_{frac[2]}.vcf', 'test_vcfs/'])

# Compress the vcf
subprocess.run(['bgzip', f'test_vcfs/tiddit_{frac[2]}.vcf'])

# Index the compressed vcf
subprocess.run(['tabix', '-p', 'vcf', f'test_vcfs/tiddit_{frac[2]}.vcf.gz'])

# Write results to CSV; create headers only if needed
write_header = (
    not os.path.exists(outfile) or os.path.getsize(outfile) == 0
)

with open(outfile, "a", newline="") as csvfile:
    writer = csv.writer(csvfile)

    if write_header:
        writer.writerow([
            "tool", "input",
            "runtime_seconds", "peak_memory_mb", "exit_code"
        ])

    writer.writerow([
        "TIDDIT", filename,
        round(runtime, 3), peak_memory, result.returncode
    ])
