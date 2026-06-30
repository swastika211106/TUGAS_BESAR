import streamlit as st
import pandas as pd
from utils import load, save, next_id, log_activity

def show():
    st.title("Master Barang")
    
    # Memuat seluruh data inventaris dan daftar kategori dari database
    items = load('inventory')
    kategori_list = [k['name'] for k in load('kategori')]
    
    search_query = st.text_input("🔍 Cari Barang (Ketik kode, nama, atau kategori...)", key="search_mb_top").lower()
    st.markdown("<br>", unsafe_allow_html=True)

    # Kolom untuk menambah barang telah dipindahkan ke Barang Masuk

    # Mengecek apakah ada data inventaris
    if items:
        filtered_items = items
        # Blok logika untuk fitur pencarian / filter data
        if search_query:
            filtered_items = [i for i in items if search_query in str(i.get('name', '')).lower() or search_query in str(i.get('code', '')).lower() or search_query in str(i.get('category', '')).lower()]
            
        if not filtered_items:
            st.info("Pencarian tidak menemukan hasil.")
        else:
            cols = {
                "code": "Kode Barang",
                "name": "Nama Barang",
                "category": "Kategori",
                "stock": "Stok",
                "unit": "Satuan",
                "buyPrice": "Harga Beli",
                "sellPrice": "Harga Jual"
            }
            from utils_table import render_animated_table
            render_animated_table(filtered_items, cols)
        
        # Simple edit/delete mechanism:
        role = st.session_state['user']['role'].lower()
        # Blok logika untuk aksi hapus barang (hanya bisa diakses oleh admin/manajemen)
        if role in ['admin', 'manajemen']:
            st.markdown("### Aksi")
            colA, colB = st.columns(2)
            with colA:
                del_opts = {f"{i['code']} - {i['name']}": i['code'] for i in items}
                to_delete_label = st.selectbox("Pilih Barang untuk Dihapus", options=[""] + list(del_opts.keys()))
                if st.button("Hapus"):
                    if to_delete_label:
                        to_delete = del_opts[to_delete_label]
                        items = [i for i in items if i['code'] != to_delete]
                        save('inventory', items)
                        log_activity(st.session_state['user']['username'], 'Hapus Master Barang', f"Menghapus barang dengan kode {to_delete}")
                        st.success("Barang dihapus!")
                        st.rerun()
