# Website Fingerprinting Machine Learning Project

This project implements machine learning models for website fingerprinting classification using neural networks built with PyTorch.

## Overview

Website fingerprinting is a technique used to identify which website a user is visiting by analyzing network traffic patterns, even when the traffic is encrypted. This project implements and compares different neural network architectures for this classification task.

## Features

- **Data Collection**: Web scraping and traffic pattern collection
- **Data Processing**: Normalization and preprocessing of network traces
- **Machine Learning Models**: 
  - Basic CNN model for website classification
  - Complex CNN model with batch normalization and dropout
- **Model Evaluation**: Comprehensive evaluation with classification reports
- **Web Interface**: Flask-based web application for model inference

## Project Structure

```
├── app.py                    # Flask web application
├── collect.py               # Data collection script
├── database.py              # Database operations
├── normalize.py             # Data normalization utilities
├── train.py                 # Model training and evaluation
├── monitor_db.py           # Database monitoring tools
├── dataset.json            # Raw dataset
├── normalized_dataset.json # Processed dataset
├── requirements.txt        # Python dependencies
├── saved_models/           # Trained model files
│   ├── basic_model.pth
│   ├── complex_model.pth
│   └── best_model.pth
└── static/                 # Web interface files
    ├── index.html
    ├── index.js
    └── heatmaps/           # Generated visualizations
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd <repository-name>
```

2. Create a virtual environment:
```bash
python3 -m venv my_project_env
source my_project_env/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Training Models

To train the machine learning models:

```bash
python train.py
```

This will:
- Load and preprocess the dataset
- Train both basic and complex CNN models
- Evaluate model performance
- Save the best performing model

### Running the Web Application

To start the Flask web interface:

```bash
python app.py
```

The application will be available at `http://localhost:5000`

### Data Collection

To collect new training data:

```bash
python collect.py
```

### Data Processing

To normalize and preprocess the dataset:

```bash
python normalize.py
```

## Model Architecture

### Basic Model
- 1D Convolutional layers for feature extraction
- Max pooling for dimensionality reduction
- Fully connected layers for classification
- Dropout for regularization

### Complex Model
- Enhanced CNN architecture with batch normalization
- Multiple convolutional layers with increasing depth
- Advanced regularization techniques
- Higher capacity for complex pattern recognition

## Configuration

Key parameters can be adjusted in `train.py`:

- `INPUT_SIZE`: Size of input feature vectors (default: 1000)
- `HIDDEN_SIZE`: Hidden layer dimensions (default: 128)
- `BATCH_SIZE`: Training batch size (default: 64)
- `EPOCHS`: Number of training epochs (default: 50)
- `LEARNING_RATE`: Optimizer learning rate (default: 1e-4)

## Results

The models are evaluated using:
- Classification accuracy
- Per-class precision and recall
- F1-scores
- Confusion matrices

## Requirements

See `requirements.txt` for a complete list of dependencies. Key packages include:
- PyTorch
- Flask
- scikit-learn
- NumPy
- Matplotlib

## License

This project is for educational and research purposes.
