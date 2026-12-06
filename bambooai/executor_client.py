# executor_client.py

import requests
import pandas as pd
from typing import Optional, Dict, Any, List
import logging
import os
from datetime import datetime

class ExecutorAPIClient:
    def __init__(self, base_url: str = None):
        self.base_url = base_url
        
    def log_to_file(self, message):
        """The executor client's line in the box's code_executor.log - only where APP_ROOT_DIR names a
        folder that exists (the hosted box). Elsewhere it goes to the logger (found on the Mac,
        2026-09-15: the hard-coded path aborted every reproduction run)."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        root = os.getenv('APP_ROOT_DIR')
        path = os.path.join(root, 'orchestration', 'logs', 'code_executor.log') if root else None
        if path and os.path.isdir(os.path.dirname(path)):
            try:
                with open(path, 'a') as f:
                    f.write(f"[INFO] {timestamp} - {message}\n")
                return
            except OSError:
                pass
        logging.getLogger(__name__).debug(message)

    def execute_code(self, code: str,
                    output_manager: Optional[Any] = None,
                    kill_signal: Optional[bool] = False,
                    df_id: Optional[str] = None, 
                    patch_code: Optional[str] = None,
                    plots_dir: Optional[str] = None,
                    plot_format: Optional[str] = None,
                    generated_datasets_path: Optional[list] = None,
                    persist_df: bool = True,
                    timeout: Optional[int] = None) -> Dict[str, Any]:
    
        """Execute code via the executor API"""
        self.log_to_file(f"Starting API execution with DataFrame ID={df_id}")

        # Set Timeout for the request (a caller replaying a long analysis passes its own)
        timeout = int(timeout) if timeout else 300
        
        data = {
            'code': code,
            'df_id': df_id,
            # False after an investigation: that script is a consolidation and is
            # told the frame arrives as uploaded, so its derived columns must not
            # persist into the shared cached copy.
            'persist_df': persist_df,
            'patch_code': patch_code,
            'plots_dir': plots_dir,
            'plot_format': plot_format,
            'generated_datasets_path': generated_datasets_path,
            'timeout': timeout
        }

        try:
            self.log_to_file(f"Sending request to {self.base_url}/execute")
            response = requests.post(f"{self.base_url}/execute", json=data, timeout=timeout + 60)
            response.raise_for_status()
            
            api_result = response.json()

            # Check for timeout
            if api_result.get('timeout'):
                self.log_to_file(f"Task timed out after {timeout} seconds")
                output_manager.display_system_messages(f"Execution timed out after {timeout} seconds.")
                # TODO: Add your timeout handling logic here
                pass

            has_results = bool(api_result.get('results'))
            has_error = bool(api_result.get('error'))
            num_plots = len(api_result.get('plot_images', []))
            num_datasets = len(api_result.get('generated_datasets', []))
            
            self.log_to_file(
                f"Received API response - "
                f"Results: {'Yes' if has_results else 'No'}, "
                f"Errors: {'Yes' if has_error else 'No'}, "
                f"Plots: {num_plots}, "
                f"Generated Datasets: {num_datasets}"
            )

            return api_result
            
        except requests.RequestException as e:
            self.log_to_file(f"Failed to execute code via API: {str(e)}")
            return {
                'results': None,
                'error': str(e),
                'plot_images': [],
                'generated_datasets': []
            }

    def compute_dataframe_sample(self, df_id: str, order_by: str = 'Datetime', ascending: bool = False) -> Optional[pd.DataFrame]:
        """Call the executor API to compute DataFrame index"""
        self.log_to_file(f"Attempting to compute index for df_id={df_id}")
        try:
            response = requests.post(
                f"{self.base_url}/df_utils/compute_df_sample",
                json={
                    'df_id': df_id
                }
            )
            response.raise_for_status()
            result = response.json()
            
            if 'error' in result:
                self.log_to_file(f"Error computing index: {result['error']}")
                return None
                
            self.log_to_file(f"Successfully computed index for df_id={df_id}")
            df = pd.DataFrame(result['data'], columns=result['columns'])
            return df
            
        except requests.RequestException as e:
            self.log_to_file(f"Failed to compute index via API: {str(e)}")
            return None
        
    def aux_page(self, path: str, offset: int = 0, limit: int = 50, order_by: Optional[str] = None, ascending: bool = True) -> Optional[dict]:
        """One page of an auxiliary file on the executor, for the Data tab's grid (None if the image lacks /aux_page)."""
        try:
            r = requests.post(f"{self.base_url}/aux_page", json={'path': path, 'offset': offset, 'limit': limit, 'order_by': order_by, 'ascending': bool(ascending)}, timeout=60)
            if r.status_code == 200:
                return r.json()
            self.log_to_file(f"aux_page failed: {r.status_code} {r.text[:200]}")
        except Exception as exc:                                # noqa: BLE001
            self.log_to_file(f"aux_page error: {exc}")
        return None

    def read_aux_dataset(self, path: str) -> Optional[str]:
        """An auxiliary file on the executor, whole, as text (the context and codes files, docs/CONTEXT_DESIGN.md);
        None when the image lacks the route or the file is not there."""
        try:
            r = requests.post(f"{self.base_url}/file_utils/read_aux_dataset", json={'file_path': path}, timeout=60)
            if r.status_code == 200:
                return (r.json() or {}).get('text')
            self.log_to_file(f"read_aux_dataset failed: {r.status_code} {r.text[:200]}")
        except Exception as exc:                                # noqa: BLE001
            self.log_to_file(f"read_aux_dataset error: {exc}")
        return None

    def export(self, df_id: str = None, path: str = None) -> Optional[bytes]:
        """What the executor holds, as a file's bytes (the lock of training mode, bambooai/training.py): the main table as
        parquet, or a file beside it as it is. None when the image lacks the route (before v80) or the thing is not there."""
        try:
            r = requests.get(f"{self.base_url}/cache/export", params={'df_id': df_id} if df_id else {'path': path}, timeout=600)
            if r.status_code == 200:
                return r.content
            self.log_to_file(f"export failed: {r.status_code} {r.text[:200]}")
        except Exception as exc:                                # noqa: BLE001
            self.log_to_file(f"export error: {exc}")
        return None

    def upload_dataset(self, name: str, stream, df_id: str, content_type: str = 'application/octet-stream') -> None:
        """Put a main table on the executor under `df_id`: the file as it is, read there by the type its name ends in. The
        page's upload and a runner's episode (bambooai/runner.py) both come here. Raises where the executor does not take it."""
        response = requests.post(f"{self.base_url}/upload_dataset", files={'file': (name, stream, content_type)}, data={'df_id': df_id})
        response.raise_for_status()

    def upload_aux_file(self, path: str, text) -> bool:
        """Write an auxiliary file's text - or its bytes as they are - to the executor at the path the load gave it
        (datasets/<user>/<key mark>/<name>): the codes file and the context file with its renderings
        (docs/CONTEXT_DESIGN.md §4 F1), a dataset's files for an episode. The upload route saves under
        datasets/<user_id>/<filename>, so the folder between is sent as the user id - the same route, no image change."""
        try:
            rel = path.replace('\\', '/')
            rel = rel[len('datasets/'):] if rel.startswith('datasets/') else rel
            folder, _, name = rel.rpartition('/')
            if not folder or not name:
                self.log_to_file(f"upload_aux_file: not a datasets path: {path}")
                return False
            r = requests.post(f"{self.base_url}/file_utils/upload_aux_dataset", files={'file': (name, text if isinstance(text, bytes) else text.encode('utf-8'))},
                              data={'user_id': folder}, timeout=120)
            if r.status_code == 200:
                return True
            self.log_to_file(f"upload_aux_file failed for {path}: {r.status_code} {r.text[:200]}")
        except Exception as exc:                                # noqa: BLE001
            self.log_to_file(f"upload_aux_file error for {path}: {exc}")
        return False

    # ---- the thread's documents on the executor (docs/DOCUMENTS_DESIGN.md) ----
    def documents_inventory(self, user_id: str) -> Optional[dict]:
        """{relative path: sha256} of the executor's documents folder; None when the image lacks the route."""
        try:
            r = requests.get(f"{self.base_url}/file_utils/documents", params={'user_id': user_id}, timeout=30)
            if r.status_code == 200:
                return (r.json() or {}).get('files', {})
            self.log_to_file(f"documents inventory failed: {r.status_code} {r.text[:200]}")
        except Exception as exc:                                # noqa: BLE001
            self.log_to_file(f"documents inventory error: {exc}")
        return None

    def upload_document(self, user_id: str, rel: str, path: str) -> bool:
        try:
            with open(path, 'rb') as f:
                r = requests.post(f"{self.base_url}/file_utils/upload_document", files={'file': (os.path.basename(path), f)},
                                  data={'user_id': user_id, 'path': rel}, timeout=120)
            if r.status_code == 200:
                return True
            self.log_to_file(f"document upload failed for {rel}: {r.status_code} {r.text[:200]}")
        except Exception as exc:                                # noqa: BLE001
            self.log_to_file(f"document upload error for {rel}: {exc}")
        return False

    def remove_document(self, user_id: str, rel: str) -> bool:
        """Remove one file (D3/text.md) or a whole document (D3)."""
        try:
            r = requests.post(f"{self.base_url}/file_utils/remove_document", json={'user_id': user_id, 'path': rel}, timeout=30)
            return r.status_code == 200
        except Exception as exc:                                # noqa: BLE001
            self.log_to_file(f"document remove error for {rel}: {exc}")
            return False

    def sync_documents(self, user_id: str, tdir: str) -> tuple:
        """Mirror the thread's documents (text.json, text.md, tables - never the original) into the executor's
        datasets/<user>/documents/, by content: what is missing or changed is sent, what the thread no
        longer has is removed. Returns (sent, removed) - or None when the executor has no documents route
        (an image from before 2026-10-03): the kernel then has no copy, and the caller must say so rather
        than let the analyst look for files that are not there."""
        from bambooai import documents as docs
        present = self.documents_inventory(user_id)
        if present is None:
            return None
        manifest = docs.load_manifest(tdir)
        wanted = [f for d in manifest.get('documents', []) for f in docs.kernel_files(tdir, d)]
        send, delete = docs.sync_plan(wanted, present)
        sent = sum(1 for rel, src, _ in send if self.upload_document(user_id, rel, src))
        removed = sum(1 for rel in delete if self.remove_document(user_id, rel))
        return sent, removed

    def cache_preview(self, df_id: str) -> Optional[dict]:
        """What the executor knows about a cached frame (2026-10-10, routines): its metadata (source, original
        filename, date range, the loader's details), columns, dtypes and shape; None when it is not in the cache."""
        try:
            r = requests.get(f"{self.base_url}/cache/preview/{df_id}", timeout=30)
            if r.status_code == 200:
                return r.json()
            self.log_to_file(f"cache_preview: {r.status_code} for {df_id}")
        except Exception as exc:                                # noqa: BLE001
            self.log_to_file(f"cache_preview error: {exc}")
        return None

    def executor_build(self) -> Optional[str]:
        """The executor image's build stamp from /health (None for images before 2026-09-07)."""
        try:
            r = requests.get(f"{self.base_url}/health", timeout=10)
            if r.status_code == 200:
                return (r.json() or {}).get('build')
        except Exception:                                   # noqa: BLE001
            pass
        return None

    def dataframe_page(self, df_id: str, offset: int = 0, limit: int = 50, order_by: Optional[str] = None,
                       ascending: bool = True) -> Optional[Dict[str, Any]]:
        """One page of the cached dataframe (rows as JSON, columns, dtypes, total) for the Data tab."""
        try:
            response = requests.post(f"{self.base_url}/dataframe_page", json={
                'df_id': df_id, 'offset': int(offset), 'limit': int(limit), 'order_by': order_by, 'ascending': bool(ascending)}, timeout=60)
            if response.status_code == 200:
                return response.json()
            self.log_to_file(f"dataframe_page failed: {response.status_code} {response.text[:200]}")
            return None
        except Exception as e:                              # noqa: BLE001
            self.log_to_file(f"dataframe_page error: {e}")
            return None

    def dataframe_summary_to_string(self, df_id: str) -> Optional[str]:
        """Call the executor API to get DataFrame summary"""
        self.log_to_file(f"Attempting to get summary for df_id={df_id}")
        try:
            response = requests.post(
                f"{self.base_url}/df_utils/df_summary",
                json={'df_id': df_id}
            )
            response.raise_for_status()
            result = response.json()
            
            if 'error' in result:
                self.log_to_file(f"Error getting summary: {result['error']}")
                return None
                
            self.log_to_file(f"Successfully got summary for df_id={df_id}")
            return result['data']
            
        except requests.RequestException as e:
            self.log_to_file(f"Failed to get summary via API: {str(e)}")
            return None

    def get_dataframe_columns(self, df_id: str) -> Optional[Dict[str, Any]]:
        """Call the executor API to get DataFrame columns"""
        self.log_to_file(f"Attempting to get columns for df_id={df_id}")
        try:
            response = requests.post(
                f"{self.base_url}/df_utils/df_columns",
                json={'df_id': df_id}
            )
            response.raise_for_status()
            result = response.json()
            
            if 'error' in result:
                self.log_to_file(f"Error getting columns: {result['error']}")
                return None
                
            self.log_to_file(f"Successfully got columns for df_id={df_id}")
            return result
            
        except requests.RequestException as e:
            self.log_to_file(f"Failed to get columns via API: {str(e)}")
            return None
        
    def aux_datasets_to_string(self, file_paths: List[str], num_rows: int = 5) -> Optional[str]:
        """Call the executor API to get string representation of auxiliary datasets."""
        self.log_to_file(f"Attempting to get aux datasets string for paths: {file_paths}, num_rows: {num_rows}")
        try:
            response = requests.post(
                f"{self.base_url}/file_utils/aux_datasets_to_string",
                json={'file_paths': file_paths, 'num_rows': num_rows}
            )
            response.raise_for_status()
            result = response.json()
            
            if 'error' in result:
                self.log_to_file(f"Error getting aux datasets string: {result['error']}")
                return None  # Or consider returning result['error'] to propagate the message
                
            self.log_to_file(f"Successfully got aux datasets string for paths: {file_paths}")
            return result.get('data') # Expects {'data': 'output_string'}
            
        except requests.RequestException as e:
            self.log_to_file(f"Failed to get aux datasets string via API: {str(e)}")
            return None

    def get_aux_datasets_columns(self, file_paths: List[str]) -> Optional[str]:
        """Call the executor API to get column names of auxiliary datasets."""
        self.log_to_file(f"Attempting to get aux datasets columns for paths: {file_paths}")
        try:
            response = requests.post(
                f"{self.base_url}/file_utils/get_aux_datasets_columns",
                json={'file_paths': file_paths}
            )
            response.raise_for_status()
            result = response.json()
            
            if 'error' in result:
                self.log_to_file(f"Error getting aux datasets columns: {result['error']}")
                return None
                
            self.log_to_file(f"Successfully got aux datasets columns for paths: {file_paths}")
            return result.get('data') # Expects {'data': 'columns_string'}
            
        except requests.RequestException as e:
            self.log_to_file(f"Failed to get aux datasets columns via API: {str(e)}")
            return None

    def compute_aux_dataset_sample(self, file_paths: List[str], num_rows: int = 100) -> Optional[List[str]]:
        """Call the executor API to compute HTML samples of auxiliary datasets."""
        self.log_to_file(f"Attempting to compute aux dataset sample for paths: {file_paths}, num_rows: {num_rows}")
        try:
            response = requests.post(
                f"{self.base_url}/file_utils/compute_aux_dataset_sample",
                json={'file_paths': file_paths, 'num_rows': num_rows}
            )
            response.raise_for_status()
            result = response.json()
            
            if 'error' in result:
                self.log_to_file(f"Error computing aux dataset sample: {result['error']}")
                return None
                
            self.log_to_file(f"Successfully computed aux dataset sample for paths: {file_paths}")
            return result.get('html_results') # Expects {'html_results': ['html_string1', ...]}
            
        except requests.RequestException as e:
            self.log_to_file(f"Failed to compute aux dataset sample via API: {str(e)}")
            return None