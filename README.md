# Structural Variant Caller Benchmarking Project
Project for BIOI500 Advanced Bioinformatics benchmarking structural variant callers

## Overview
In this project, we benchmark four different Structural Variant callers on memory usage, runtime, and accuracy. When looking at all the tools, we first need to establish a baseline of operation. For inputs, we are ideally looking at short-read, human paired-end sequencing, preferably BAM files. However, after that shared similarity of inputs, the way these programs build alignment and identify SV’s is diverse. The tools we are testing are Delly, Lumpy, Manta, and TIDDIT. For the testing dataset, we are using a GRCh38 chromosome 20 BAM file from NIST's Genome in a Bottle.

## Installation Instructions
To run the benchmarking pipeline, clone the repo and move into the directory through the terminal:
```
git clone https://github.com/leahbriscoe830/bioi500_sv_benchmark.git
cd bioi500_sv_benchmark
```

To test the tools, you will need to install Miniconda and create the conda environments found in the envs folder (do these steps only once):
```
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
source ~/miniconda3/bin/activate
```

For each .yaml file in envs use the code below, replacing tool name with each file accordingly:
```
conda env create -f envs/conda_{tool name}_env.yaml
```

To get the subsamples needed for the data size comparison run:
```
python extra_scripts/Data_splitting_Script.py -i test_data/HG002.GRCh38.300x_chr20_0pct.bam
```
Note: The code above is for the example dataset; for your own study, replace the input with the desired file.

For our example dataset, download it from https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/. To download the specific file, use the code below. (Note: For Dr. Wheeler, it is already installed on the server under /home/brendonleah/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna)
```
wget https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna.gz

unzip -d GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna.gz
```

The entire pipeline for measuring complexity and accuracy has been streamlined by the bash script Automation.sh. The general format of your command should be the following:
```
bash Automation.sh -i subsamples/ -r path/to/referencefasta -c /home/{user}/miniconda3/envs/manta_env/bin/configManta.py -t path/to/truthsetvcf -b path/to/benchmarkbed
```
Note that you do have to replace {user) with your user ID on your sever/machine in the above command. It is recommended that you run the file using nohup due to the long terminal outputs of the tools.

To get the comparison graphs, run the following code once you have CSV results from the pipeline:
```
python extra_scripts/graphing.py
```

## Test Data
Example data for this project comes from [NIST's Genome in a Bottle](https://ftp-trace.ncbi.nlm.nih.gov/ReferenceSamples/giab/data/AshkenazimTrio/HG002_NA24385_son/NIST_HiSeq_HG002_Homogeneity-10953946/NHGRI_Illumina300X_AJtrio_novoalign_bams/). All tools require a GRCh38 reference FASTA file. Accuracy testing with [truvari](https://github.com/acenglish/truvari) requires a truth set VCF and benchmark BED file for GRCh38 chromosome 20. Test data for running this file can be found in the test_data directory of this repository (WIP).

## Tool Instructions
Before running any of the tool scripts, downsample your input .bam file using the Data_splitting_Script.py.

### Delly
Delly operates by incorporating paired ends, split reads, and read depth to detect possible insertions, deletions, inversions, or translocations. Clustering each type of read individually and combining results to find possible breakpoints. For our testing we used Delly version 2.6.0.

To test lumpy by itself for time and memory complexity on a single BAM file, activate the lumpy_env conda environment and run the lumpy_complexity.py script. When prompted for input, enter the paths to your input BAM file, output CSV, and reference FASTA:
```
python lumpy_complexity.py -i subsamples/ -o benchmark_complexity.csv -r path/to/referencefasta
```
### TIDDIT
TIDDIT uses a clustering algorithm that incorporates discordant pairs, split reads, and coverage signals to create breakpoint predictors that are then filtered into SV calls. Through this filtering, it removes any ambiguous signals or inconsistent coverage patterns. Our tests were done using TIDDIT version 3.9.5.

To test lumpy by itself for time and memory complexity on a single BAM file, activate the lumpy_env conda environment and run the lumpy_complexity.py script. When prompted for input, enter the paths to your input BAM file, output CSV, and reference FASTA:
```
python lumpy_complexity.py -i subsamples/ -o benchmark_complexity.csv -r path/to/referencefasta
```
### Lumpy
The lumpy algorithm uses what the authors call a probabilistic framework. Lumpy considers discordant and split end reads and creates a probability distribution for predicted breakpoints, where it then clusters breakpoints into variant types. This project tests lumpy-sv version 0.3.1 using the simplified lumpyexpress command.

To test lumpy by itself for time and memory complexity on a single BAM file, activate the lumpy_env conda environment and run the lumpy_complexity.py script. When prompted for input, enter the paths to your input BAM file, output CSV, and reference FASTA:
```
python lumpy_complexity.py -i subsamples/ -o benchmark_complexity.csv -r path/to/referencefasta
```
The script will write time (sec) and memory (MB) complexity to the output CSV.

### Manta
Manta utilizes a scoring model based on germline or somatic variants. First, the algorithm constructs a graph of breakpoints in the input, and edges in the graph are analyzed during a variant hypothesis stage. Hypothesized variants are aligned back to the genome and are given a quality score based on the variant model (somatic or germline). This project evaluates Manta version 1.6.0.

To test Manta by itself for time and memory complexity on a single BAM file, activate the manta_env conda environment and run the manta_complexity.py script. When prompted for input, enter the paths to your input BAM file, output CSV, and reference FASTA, and configManta.py file found in your conda environment bin:
```
python manta_complexity.py -i subsamples/ -o benchmark_complexity.csv -r path/to/referencefasta -c /home/{user}/miniconda3/envs/manta_env/bin/configManta.py
```
The script will write time (sec) and memory (MB) complexity to the output CSV.

## Outputs
### CSVs
* benchmark_complexity.csv
* benchmark_accuracy.csv
* benchmark_indel.csv
### Plots
* memory_comparison
* runtime_comparison
* precision, recall, f1

## Tool References

Delly: https://github.com/dellytools/delly

TIDDIT: https://github.com/SciLifeLab/TIDDIT

Lumpy: https://github.com/arq5x/lumpy-sv

Manta: https://github.com/Illumina/manta

##Full Data
The data included in example data is a small percentage of the full HG002_NA24385_son dataset. The full thing can be downloaded at https://ftp-trace.ncbi.nlm.nih.gov/ReferenceSamples/giab/data/AshkenazimTrio/HG002_NA24385_son/NIST_HiSeq_HG002_Homogeneity-10953946/NHGRI_Illumina300X_AJtrio_novoalign_bams/ or with the code below:
```
wget https://ftp-trace.ncbi.nlm.nih.gov/ReferenceSamples/giab/data/AshkenazimTrio/HG002_NA24385_son/NIST_HiSeq_HG002_Homogeneity-10953946/NHGRI_Illumina300X_AJtrio_novoalign_bams/HG002.GRCh38.300x_chr20.bam
```
