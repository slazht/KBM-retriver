"""
title: Knowledge Base Management Retrivers
description: A comprehensive tool for interacting Knowledge Base Management Collections, view Collection list and view file inside the collections.
repository: https://github.com/slazht/KBM-retriver
author: @slazht
author_url: https://github.com/slazht
version: 0.0.1
changelog:
  - 0.0.1: Initial release with comprehensive KBM integration capabilities
"""

import requests
import json
from pydantic import BaseModel, Field
from typing import List, Dict, Any

class Valves(BaseModel):
    """Konfigurasi untuk Tool Daftar Knowledge Base."""
    api_token: str = Field(
        ..., 
        description="Token Bearer untuk otorisasi API Knowledge Base.",
        # secret=True  # Buka komentar jika Anda ingin token disembunyikan di UI
    )
    
class Tools:
    def __init__(self):
        self.valves = Valves()

    def daftar_knowledge_base(self) -> str:
        """
        Mengambil daftar knowledge base dan memformatnya menjadi output yang sederhana 
        (nama koleksi, deskripsi, dan nama file) menggunakan Header Otorisasi Bearer.
        """
        api_url = "http://103.56.235.250:7000/api/v1/knowledge/list"
        
        headers = {
            "Authorization": f"Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IjE4M2E3ZjY5LTJjZmQtNGViNC04ZTcyLTQ0ZjFiZWMwMTMxYSIsImV4cCI6MTc2NzI0NjM2MiwianRpIjoiNmI2NDZlMjgtYjlkZi00ZDRmLTkxY2ItODdmYmViMjBhZWY1In0.whBs5D9UfDVnxJNqJKPkNCzWZq0K-CnSuo6PtKSk7m8",
            "Content-Type": "application/json" 
        }
        
        try:
            # Lakukan panggilan GET ke API
            response = requests.get(api_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                raw_data: List[Dict[str, Any]] = response.json()
                
                # --- LOGIKA PARSING BARU ---
                simplified_list = []
                for collection in raw_data:
                    # Ambil nama dan deskripsi
                    name = collection.get("name", "Nama Tidak Tersedia")
                    description = collection.get("description", "Deskripsi Tidak Tersedia")
                    
                    # Ambil daftar nama file
                    files_raw = collection.get("files", [])
                    file_names = []
                    for file in files_raw:
                        # Akses 'name' di dalam 'meta'
                        file_name = file.get("meta", {}).get("name", "File Name Not Available")
                        file_names.append(file_name)
                    
                    # Tambahkan ke daftar yang disederhanakan
                    simplified_list.append({
                        "name": name,
                        "description": description,
                        "files": file_names
                    })
                # --- AKHIR LOGIKA PARSING BARU ---

                # Kembalikan hasilnya dalam format JSON string yang mudah dibaca oleh LLM
                return json.dumps(simplified_list, indent=4)

            else:
                # Penanganan Error Otorisasi
                if response.status_code in [401, 403]:
                     return f"Gagal otorisasi. Pastikan Token Bearer (Status Code {response.status_code}) sudah benar."
                
                return (
                    f"Gagal mengambil daftar knowledge base. "
                    f"Status Code: {response.status_code}, Respons: {response.text}"
                )
        
        except requests.exceptions.RequestException as e:
            return f"Terjadi kesalahan saat memanggil API: {e}"