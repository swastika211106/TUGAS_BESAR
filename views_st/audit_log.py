import streamlit as st
import pandas as pd
from utils import get_db

def show():
    st.title("Log Audit (Riwayat Aktivitas)")
    st.markdown("<p style='color: #9ca3af; margin-top: -15px; margin-bottom: 25px;'>Riwayat aktivitas seluruh pengguna dalam sistem (Keamanan & Audit).</p>", unsafe_allow_html=True)
    
    try:
        # Memuat seluruh data log audit dari database, diurutkan dari yang terbaru
        with get_db() as conn:
            cur = conn.execute("SELECT timestamp, username, action, details FROM audit_log ORDER BY id DESC")
            logs = [dict(row) for row in cur.fetchall()]
            
        if logs:
            df = pd.DataFrame(logs)
            df.columns = ['Waktu', 'Pengguna', 'Aksi', 'Detail']
            
            # Blok fungsi pewarnaan baris tabel berdasarkan jenis aksi (hapus=merah, tambah=hijau, ubah=kuning)
            # Highlight colors based on action
            def color_action(val):
                color = '#f3f4f6'
                if 'Hapus' in val or 'Delete' in val:
                    color = '#ef4444' # Red
                elif 'Tambah' in val or 'Add' in val:
                    color = '#10b981' # Green
                elif 'Ubah' in val or 'Edit' in val:
                    color = '#f59e0b' # Yellow
                return f'color: {color}; font-weight: bold;'
            
            st.dataframe(df.style.map(color_action, subset=['Aksi']), use_container_width=True, hide_index=True)
        else:
            st.info("Belum ada log aktivitas yang tercatat.")
    except Exception as e:
        st.error(f"Gagal memuat log audit: {e}")
