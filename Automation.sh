#!/bin/bash

#The purpose of this script will be to automate testing of tools and pipe results into future testing
# Example:chmod +x Automation.sh
#./Automation.sh

# Hard-coded script paths
DELLY_SCRIPT="benchmarking_scripts/Delly_complexity.py"
TIDDIT_SCRIPT="benchmarking_scripts/TIDDIT_complexity.py"
MANTA_SCRIPT="benchmarking_scripts/Manta_complexity.py"
LUMPY_SCRIPT="benchmarking_scripts/lumpy_complexity.py"
TRUVARI_SCRIPT="benchmarking_scripts/truvari_accuracy.py"

# Conda environments
DELLY_ENV="delly_env"
TIDDIT_ENV="TIDDIT_env"
MANTA_ENV="manta_env"
LUMPY_ENV="lumpy_env"
TRUVARI_ENV="truvari_env"

# Shared benchmark CSV
BENCHMARK_CSV="benchmark_complexity.csv"
ACCURACY_CSV="benchmark_accuracy.csv"


# Parse arguments
while getopts "i:r:c:t:b:" opt; do
    case $opt in
        i) INPUT_DIR="$OPTARG" ;;
        r) REFERENCE="$OPTARG" ;;
        c) MANTA_CONFIG="$OPTARG" ;;
        t) TRUTH_VCF="$OPTARG" ;;
        b) BED="$OPTARG" ;;
        *) echo "Usage: bash Automation.sh -i input_directory -r reference.fasta -c manta_config_path -t truth_set.vcf -b bed_file"
           exit 1 ;;
    esac
done


# Check arguments
if [[ ! -d "$INPUT_DIR" ]]; then
    echo "ERROR: Input directory not found"
    exit 1
fi

if [[ ! -f "$REFERENCE" ]]; then
    echo "ERROR: Reference file not found"
    exit 1
fi

if [[ ! -f "$MANTA_CONFIG" ]]; then
    echo "ERROR: configManta.py file not found"
    exit 1
fi

if [[ ! -f "$TRUTH_VCF" ]]; then
    echo "ERROR: truth set VCF file not found"
    exit 1
fi

if [[ ! -f "$BED" ]]; then
    echo "ERROR: Bed file not found"
    exit 1
fi

# Initialize Conda for this shell
source "$(conda info --base)/etc/profile.d/conda.sh"


# Find BAM files recursively
mapfile -t BAM_FILES < <(find "$INPUT_DIR" -type f -name "*.bam" | sort)


# Run tools on every BAM
for BAM in "${BAM_FILES[@]}"; do

    # Delly
    echo "Running Delly..."
    conda activate "$DELLY_ENV"

    python "$DELLY_SCRIPT" \
        -i "$BAM" \
        -o "$BENCHMARK_CSV" \
        -r "$REFERENCE"

    conda deactivate


    # TIDDIT
    echo "Running TIDDIT..."
    conda activate "$TIDDIT_ENV"

    python "$TIDDIT_SCRIPT" \
        -i "$BAM" \
        -o "$BENCHMARK_CSV" \
        -r "$REFERENCE"

    conda deactivate


    # Manta
    echo "Running Manta..."
    conda activate "$MANTA_ENV"

    python "$MANTA_SCRIPT" \
        -i "$BAM" \
        -o "$BENCHMARK_CSV" \
        -r "$REFERENCE" \
        -c "$MANTA_CONFIG"

    conda deactivate


    # Lumpy
    echo "Running Lumpy..."
    conda activate "$LUMPY_ENV"

    python "$LUMPY_SCRIPT" \
        -i "$BAM" \
        -o "$BENCHMARK_CSV" \
        -r "$REFERENCE"

    conda deactivate

done

# Find VCF files recursively
mapfile -t VCF_FILES < <(find "test_vcfs/" -type f \( -name "*pct.vcf.gz" -o -name "*pct.bcf" \) | sort)

# Run tools on every VCF
for VCF in "${VCF_FILES[@]}"; do

    # Truvari
    echo "Running Truvari..."
    conda activate "$TRUVARI_ENV"

    python "$TRUVARI_SCRIPT" \
        -i "$VCF" \
        -o "$ACCURACY_CSV" \
        -r "$REFERENCE" \
        -t "$TRUTH_VCF" \
        -b "$BED"

    conda deactivate

done
