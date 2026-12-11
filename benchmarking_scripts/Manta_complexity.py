import subprocess
import time
import os
import sys
import psutil
import argparse
import csv

# Example command: python Manta_complexity.py -i subsamples/HG002.GRCh38.300x_chr20_25pct.bam -o benchmark_complexity.csv -r data/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna -c /home/user/miniconda3/envs/manta_env/bin/configManta.py
# Function to parse command-line arguments
def check_arg(args=None):
    parser = argparse.ArgumentParser(
        description="Run manta and record runtime and peak memory in a csv."
    )
    parser.add_argument(
        "-i", "--input",
        help="Directory where input BAM/CRAM subsampled files are located",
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
    parser.add_argument(
        "-c", "--config_path",
        help="Path to you configManta.py file, located in /home/usr/miniconda3/envs/manta_env/bin",
        required=True
    )
    return parser.parse_args(args)

# Retrieve command-line arguments
arguments = check_arg(sys.argv[1:])
infile = arguments.input
outfile = arguments.output
reference = arguments.reference
path_to_config = arguments.config_path


# Get full name for each file (minus extension)
filename = os.path.splitext(os.path.basename(infile))[0] # e.g. HG002.GRCh38.300x_chr20_25pct.bam
# Get subsample fraction
frac = filename.split('_') # e.g. HG002.GRCh38.300x, chr20, 25pct

# Create new directories for manta results and test VCFs if they do not exist
if not os.path.isdir('results/manta/'):
    os.makedirs('results/manta/')
if not os.path.isdir('test_vcfs/'):
    os.makedirs('test_vcfs/')

# Configure manta using configManta.py and input BAM file
subprocess.call([path_to_config, '--bam', infile, '--referenceFasta', reference, '--runDir', 'results/manta/{}/'.format(filename)])

start_time = time.time()

# Run manta
proc = subprocess.Popen(['python', 'results/manta/{}/runWorkflow.py'.format(filename), '-m', 'local']) 

# Get peak memory for manta workflow process (and subprocesses)
root_process = psutil.Process(proc.pid)
peak_memory = 0

while proc.poll() is None:
    try:
        processes = [root_process]
        processes.extend(root_process.children(recursive=True)) # get all subprocesses for manta

        current_memory = 0

        for p in processes:
            try:
                current_memory += p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        peak_memory = max(peak_memory, current_memory) # get max memory usage

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass

    time.sleep(0.1)

# Get time complexity for the manta command
end_time = time.time()

### Pre processing for the truvari benchmark ###

# Copy caller VCF into test_vcf directory, rename to appropriate frac name
subprocess.call(['cp', 'results/manta/{}/results/variants/diploidSV.vcf.gz'.format(filename), 'test_vcfs/'])
subprocess.call(['cp', 'results/manta/{}/results/variants/diploidSV.vcf.gz.tbi'.format(filename), 'test_vcfs/'])

subprocess.call(['mv', 'test_vcfs/diploidSV.vcf.gz', 'test_vcfs/manta_{}.vcf.gz'.format(frac[2])])
subprocess.call(['mv', 'test_vcfs/diploidSV.vcf.gz.tbi', 'test_vcfs/manta_{}.vcf.gz.tbi'.format(frac[2])])

# Write results to CSV; create headers only if needed
write_header = (
    not os.path.exists(outfile) or os.path.getsize(outfile) == 0)

with open(outfile, 'ab') as csvfile:
    writer = csv.writer(csvfile)

    if write_header:
        writer.writerow([
            "tool", "input",
            "runtime_seconds", "peak_memory_mb", "exit_code"
        ])
        
    writer.writerow([
        'manta', filename, 
        round(end_time - start_time, 3), peak_memory / (1024.0 ** 2), proc.returncode
    ])