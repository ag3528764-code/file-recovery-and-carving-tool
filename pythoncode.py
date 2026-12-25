

import logging
from pathlib import Path
import time
from datetime import datetime, timedelta


FILE_SIGNATURES = {
    'jpg' : [bytes([0xFF, 0xD8, 0xFF, 0xE0]), bytes([0xFF, 0xD8, 0xFF, 0xE1])],
    'png' : [bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])],
    'gif': [bytes([0x47, 0x49, 0x46, 0x38, 0x37, 0x61]), bytes([0x47, 0x49, 0x46, 0x38, 0x39, 0x61])],
    'pdf': [bytes([0x25, 0x50, 0x44, 0x46])],
    'zip': [bytes([0x50, 0x4B, 0x03, 0x04])],
    'docx': [bytes([0x50, 0x4B, 0x03, 0x04, 0x14, 0x00, 0x06, 0x00])],
    'xlsx': [bytes([0x50, 0x4B, 0x03, 0x04, 0x14, 0x00, 0x06, 0x00])],
    'pptx': [bytes([0x50, 0x4B, 0x03, 0x04, 0x14, 0x00, 0x06, 0x00])],
    'mp3': [bytes([0x49, 0x44, 0x33])],
    'mp4': [bytes([0x00, 0x00, 0x00, 0x18, 0x66, 0x74, 0x79, 0x70])],
    'avi': [bytes([0x52, 0x49, 0x46, 0x46])],
}

VALIDATION_PATTERNS = {
    'docx' : [b'word/', b'[content_Types].xml'],
    'xlsx' : [b'xl/', b'[content_Types].xml'],
    'pptx' : [b'ppt/', b'[content_Types].xml'],
    'zip' : [b'PK\x01\x02'],
    'pdf' : [b'obj', b'endobj']
}

FILE_TRAILERS = {
    'jpg': bytes([0xFF, 0xD9]),
    'png': bytes([0x49, 0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82]),
    'gif': bytes([0x00, 0x3B]),
    'pdf': bytes([0x25, 0x25, 0x45, 0x4F, 0x46]),
}


MAX_FILE_SIZES = {
    'jpg': 30 * 1024 * 1024,  # 30MB
    'png': 50 * 1024 * 1024,  # 50MB
    'gif': 20 * 1024 * 1024,  # 20MB
    'pdf': 100 * 1024 * 1024,  # 100MB
    'zip': 200 * 1024 * 1024,  # 200MB
    'docx': 50 * 1024 * 1024,  # 50MB
    'xlsx': 50 * 1024 * 1024,  # 50MB
    'pptx': 100 * 1024 * 1024,  # 100MB
    'mp3': 50 * 1024 * 1024,  # 50MB
    'mp4': 1024 * 1024 * 1024,  # 1GB
    'avi': 1024 * 1024 * 1024,  # 1GB
}


# 1 KB = 1024 bytes
# 1 MB = 1024 KB = 1024 * 1024 bytes
# 30 MB = 30 * 1024 * 1024 = 31,457,280 bytes



class FileRecoveryTool:
    def __init__(self, input_dir, output_dir, file_types = None, deep_scan = False, block_size = 512, log_level = logging.INFO, skip_existing = True, max_scan_size = None, timeout_minutes = None):
        
        """
        arguments:
            input_dir (str) : path to source device or directry
            output_dir (str) : path where to save the recover file
            file_types (list) : list of file types to recover
            deep_scan (bool) : to depply go through evry file and evry file dorectory
            block_size (int) : block size for reading data 
            log_level : set the logging level
            skip_existing (bool) : skipping the exisitn files that already in the input directory
            max_scan_size (int) : maximum number of bytes to scan
            timeout_minutes (int) : timeout in minutes
        """
        
        self.input_dir = input_dir
        # Path converts the ordinary string path to pathlib  path format
        self.output_dir = Path(output_dir)
        self.file_types = file_types if file_types else list(FILE_SIGNATURES.keys())
        self.deep_scan = deep_scan
        self.block_size = block_size
        self.skip_existing = skip_existing
        self.max_scan_size = max_scan_size
        self.timeout_minutes = timeout_minutes
        self.timeout_reached = False
        
        # set logging level
        self.setup_logging(log_level)
        
        # statistics
        self.stats = {
            "total_files_recovered" : 0,
            "recovered_by_types" : {},
            "start_time" : time.time(),
            "bytes_scanned" : 0,
            "false_positive" : 0
        }
        for file_type in self.file_types:
            self.stats['recovered_by_type'][file_type] = 0
        
        
    def setup_logging(self, log_level):
        logging.basicConfig(
            level = log_level, 
            format='%(asctime)s | %(levelname)s | %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler(f"recovery_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
            ]
            )
        self.logger = logging.getLogger('file_recovery')
    
    def _setup_timeout(self):
        
    