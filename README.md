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

Test data to run the full pipeline is located in the test_data/ directory of this repo. Note that this data is strictly to test that the pipeline will run without error and will not output practical accuracy results. The provided data includes a subsampled BAM file with index, a chromosome 20 truth set VCF with index, and a BED benchmark file. The truth set and BED file were downloaded from [NCBI](https://ftp-trace.ncbi.nlm.nih.gov/ReferenceSamples/giab/release/AshkenazimTrio/HG002_NA24385_son/v5.0q/) using wget and filtered to include only chromosome 20 with the following commands:
```
bcftools view -r chr20 HG002_GRCh38_v5.0q_stvar.vcf.gz -Oz -o HG002_GRCh38_v5.0q_chr20.vcf.gz
tabix -p vcf HG002_GRCh38_v5.0q_chr20.vcf.gz
```

To get the subsamples needed for the data size comparison, run:
```
python extra_scripts/Data_splitting_Script.py -i test_data/HG002.GRCh38.300x_chr20_0pct.bam
```
Note: The code above is for the example dataset; for your own study, replace the input with the desired file.

The reference file is not included in the test_data directory. For our example dataset, download it from https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/. To download the specific file, use the code below. (Note: For Dr. Wheeler, it is already installed on the server under /home/brendonleah/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna)
```
wget https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/000/001/405/GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna.gz

unzip -d GCA_000001405.15_GRCh38/seqs_for_alignment_pipelines.ucsc_ids/GCA_000001405.15_GRCh38_no_alt_plus_hs38d1_analysis_set.fna.gz
```

The entire pipeline for measuring complexity and accuracy has been streamlined by the bash script Automation.sh. The general format of your command should be the following:
```
bash Automation.sh -i test_data/ -r path/to/referencefasta -c /home/{user}/miniconda3/envs/manta_env/bin/configManta.py -t test_data/HG002_GRCh38_v5.0q_chr20.vcf.gz -b test_data/HG002_GRCh38_v5.0q_chr20.benchmark.bed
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

To test Delly by itself for time and memory complexity on a single BAM file, activate the delly_env conda environment and run the Delly_complexity.py script. When prompted for input, enter the paths to your input BAM file, output CSV, and reference FASTA:
```
python Delly_complexity.py -i subsamples/ -o benchmark_complexity.csv -r path/to/referencefasta
```
### TIDDIT
TIDDIT uses a clustering algorithm that incorporates discordant pairs, split reads, and coverage signals to create breakpoint predictors that are then filtered into SV calls. Through this filtering, it removes any ambiguous signals or inconsistent coverage patterns. Our tests were done using TIDDIT version 3.9.5.

To test TIDDIT by itself for time and memory complexity on a single BAM file, activate the TIDDIT_env conda environment and run the TIDDIT_complexity.py script. When prompted for input, enter the paths to your input BAM file, output CSV, and reference FASTA:
```
python TIDDIT_complexity.py -i subsamples/ -o benchmark_complexity.csv -r path/to/referencefasta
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
Example outputs for our pipeline can be found in the results/ directory. These were generated using the graphing.py script found in the extra_scripts directory.

### CSVs
* benchmark_complexity.csv - CSV that records runtime (seconds), peak memory usage (MB), and exit code for each subsampled BAM file for each tool.
* benchmark_accuracy.csv - CSV that records precision, recall, and F1 scores calculated by truvari for each VCF file (all subsamples).
* benchmark_indel.csv - CSV that records precision, recall, and F1 scores calculated by truvari for each indel-specific VCF file (100% INS/DEL VCFs only).
### Plots (.png)
* memory_comparison - Bar plot comparing caller peak memory usage (MB) across subsampled BAMs for each tool.
* runtime_comparison - Bar plot comparing caller runtime (minutes) across subsampled BAMs for each tool.
* precision, recall, F1 - Bar plots comparing either precision, recall, or F1 scores for each tool faceted by subsample size.
* indel_comparison - Bar plots faceted by accuracy metric comparing four tools for both insertion and deletion accuracy. 

## Tool References

Delly: https://github.com/dellytools/delly

TIDDIT: https://github.com/SciLifeLab/TIDDIT

Lumpy: https://github.com/arq5x/lumpy-sv

Manta: https://github.com/Illumina/manta

Truvari (for accuracy testing): https://github.com/acenglish/truvari
