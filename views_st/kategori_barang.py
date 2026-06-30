import streamlit as st
import pandas as pd
from utils import load, save, next_id, log_activity

def show():
    st.title("Kategori Barang")
    
    # Memuat seluruh data kategori dari database
    items = load('kategori')
    
    search_query = st.text_input("🔍 Cari Kategori (Ketik ID atau Nama Kategori...)", key="search_kat_top").lower()
    st.markdown("<br>", unsafe_allow_html=True)

    # Blok form untuk menambahkan kategori baru ke dalam database
    with st.expander("Tambah Kategori Baru"):
        with st.form("form_kategori"):
            b_name = st.text_input("Nama Kategori")
            submit = st.form_submit_button("Simpan")
            if submit:
                if b_name:
                    # Membuat ID kategori unik secara otomatis dengan format KTGxxx
                    n = len(items) + 1
                    ids = [i['kategoriId'] for i in items]
                    code = f"KTG{n:03d}"
                    while code in ids:
                        n += 1
                        code = f"KTG{n:03d}"
                        
                    new_item = {
                        'id': next_id(items),
                        'kategoriId': code,
                        'name': b_name
                    }
                    items.append(new_item)
                    save('kategori', items)
                    log_activity(st.session_state['user']['username'], 'Tambah Kategori', f"Menambahkan kategori {code} - {b_name}")
                    st.success(f"Kategori {b_name} berhasil ditambahkan!")
                    st.rerun()
                else:
                    st.error("Nama kategori harus diisi!")

    # Mengecek apakah ada data kategori, lalu menerapkan filter pencarian jika ada keyword dari user
    if items:
        filtered_items = items
        if search_query:
            filtered_items = [i for i in items if search_query in str(i.get('kategoriId', '')).lower() or search_query in str(i.get('name', '')).lower()]
            
        if not filtered_items:
            st.info("Pencarian tidak menemukan hasil.")
        else:
            cols = {
                "kategoriId": "ID Kategori",
                "name": "Nama Kategori"
            }
            from utils_table import render_animated_table
            render_animated_table(filtered_items, cols)
            
        role = st.session_state['user']['role'].lower()
        # Blok aksi hapus kategori, hanya dapat diakses oleh admin atau manajemen
        if role in ['admin', 'manajemen']:
            st.markdown("### Aksi")
            del_opts = {f"{i['kategoriId']} - {i['name']}": i['kategoriId'] for i in items}
            to_delete_label = st.selectbox("Pilih Kategori untuk Dihapus", options=[""] + list(del_opts.keys()))
            if st.button("Hapus"):
                if to_delete_label:
                    to_delete = del_opts[to_delete_label]
                    items = [i for i in items if i['kategoriId'] != to_delete]
                    save('kategori', items)
                    log_activity(st.session_state['user']['username'], 'Hapus Kategori', f"Menghapus kategori {to_delete}")
                    st.success("Kategori dihapus!")
                    st.rerun()
