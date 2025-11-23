#!/bin/bash

# Exit if any command fails
#set -e
#deactivate

# Create virtual environment
python -m venv .mine_venv

# Activate the virtual environment
source .mine_venv/bin/activate

# Upgrade pip and install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Add Jupyter kernel
# python -m ipykernel install --user --name=.mine_venv --display-name "Python (.mine_venv)"

#nbstripout --install

# To run, use - source setup.sh - in the command terminal