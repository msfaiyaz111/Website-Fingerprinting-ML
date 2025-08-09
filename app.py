from flask import Flask, send_from_directory, request, jsonify
import os
import matplotlib.pyplot as plt
import numpy as np
import io
import base64
from datetime import datetime

app = Flask(__name__)

stored_traces = []
stored_heatmaps = []
heatmap_counter = 0

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('static', path)

@app.route('/collect_trace', methods=['POST'])
def collect_trace():
    global heatmap_counter
    
    try:
        # Get trace data from request
        trace_data = request.json.get('trace', [])
        if not trace_data:
            return jsonify({'error': 'No trace data provided'}), 400
        
        # Store the trace
        stored_traces.append(trace_data)
        
        # Generate heatmap
        plt.figure(figsize=(10, 6))
        plt.imshow([trace_data], aspect='auto', cmap='hot', interpolation='nearest')
        plt.colorbar(label='Sweep Count')
        plt.title('Cache Sweep Heatmap')
        plt.xlabel('Time Window')
        plt.ylabel('Trace')
        
        # Save to buffer
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        plt.close()
        
        # Save heatmap with unique filename
        heatmap_filename = f'heatmap_{heatmap_counter}.png'
        heatmap_path = os.path.join('static', 'heatmaps', heatmap_filename)
        os.makedirs(os.path.dirname(heatmap_path), exist_ok=True)
        
        with open(heatmap_path, 'wb') as f:
            f.write(buffer.getvalue())
        
        heatmap_counter += 1
        
        # Store heatmap reference
        stored_heatmaps.append(heatmap_filename)
        
        return jsonify({
            'message': 'Trace collected successfully',
            'heatmapUrl': f'/heatmaps/{heatmap_filename}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/heatmaps/<filename>')
def serve_heatmap(filename):
    return send_from_directory(os.path.join('static', 'heatmaps'), filename)

@app.route('/api/get_traces', methods=['GET'])
def get_traces():
    return jsonify({'traces': stored_traces})

@app.route('/api/clear_results', methods=['POST'])
def clear_results():
    global stored_traces, stored_heatmaps, heatmap_counter
    
    try:
        # Clear stored data
        stored_traces = []
        stored_heatmaps = []
        
        # Clear heatmap files
        heatmap_dir = os.path.join('static', 'heatmaps')
        if os.path.exists(heatmap_dir):
            for file in os.listdir(heatmap_dir):
                os.remove(os.path.join(heatmap_dir, file))
        
        return jsonify({'message': 'Results cleared successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_results', methods=['GET'])
def get_results():
    """Endpoint to get all collected traces"""
    try:
        return jsonify({
            'traces': stored_traces,
            'status': 'success'
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)