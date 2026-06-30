import streamlit as st
import pandas as pd
from utils import load, save, next_id, log_activity

def show():
    st.title("Manajemen Supplier")
    
    # Memuat seluruh data supplier dari database
    items = load('supplier')
    
    search_query = st.text_input("🔍 Cari Supplier (Ketik ID atau Nama Supplier...)", key="search_sup_top").lower()
    st.markdown("<br>", unsafe_allow_html=True)

    # Blok form untuk menambahkan supplier baru ke dalam database
    with st.expander("Tambah Supplier Baru"):
        with st.form("form_supplier"):
            sup_code_input = st.text_input("ID Supplier (Kosongkan untuk otomatis)")
            name = st.text_input("Nama Supplier")
            address = st.text_area("Alamat")
            phone = st.text_input("Nomor Telepon")
            
            submit = st.form_submit_button("Simpan")
            if submit:
                if name:
                    # Membuat ID supplier unik: pakai input user jika ada, atau otomatis dengan format SUPxxx
                    c = sup_code_input.strip() if sup_code_input else ""
                    ids = [i['supplierId'] for i in items]
                    
                    if not c:
                        n = len(items) + 1
                        c = f"SUP{n:03d}"
                        while c in ids:
                            n += 1
                            c = f"SUP{n:03d}"
                    elif c in ids:
                        st.error("ID Supplier sudah terdaftar!")
                        st.stop()
                        
                    new_item = {
                        'id': next_id(items),
                        'supplierId': c,
                        'name': name,
                        'address': address,
                        'phone': phone
                    }
                    items.append(new_item)
                    save('supplier', items)
                    log_activity(st.session_state['user']['username'], 'Tambah Supplier', f"Menambahkan supplier {c} - {name}")
                    st.success(f"Supplier {name} berhasil ditambahkan!")
                    st.rerun()
                else:
                    st.error("Nama supplier harus diisi!")

    # Mengecek apakah ada data supplier, lalu menerapkan filter pencarian jika ada keyword dari user
    if items:
        filtered_items = items
        if search_query:
            filtered_items = [i for i in items if search_query in str(i.get('supplierId', '')).lower() or search_query in str(i.get('name', '')).lower()]
            
        if not filtered_items:
            st.info("Pencarian tidak menemukan hasil.")
        else:
            cols = {
                "supplierId": "ID Supplier",
                "name": "Nama Supplier",
                "address": "Alamat",
                "phone": "No Telepon"
            }
            from utils_table import render_animated_table
            render_animated_table(filtered_items, cols)
            
        role = st.session_state['user']['role'].lower()
        # Blok aksi hapus supplier, hanya dapat diakses oleh admin atau manajemen
        if role in ['admin', 'manajemen']:
            st.markdown("### Aksi")
            del_opts = {f"{i['supplierId']} - {i['name']}": i['supplierId'] for i in items}
            to_delete_label = st.selectbox("Pilih Supplier untuk Dihapus", options=[""] + list(del_opts.keys()))
            if st.button("Hapus"):
                if to_delete_label:
                    to_delete = del_opts[to_delete_label]
                    items = [i for i in items if i['supplierId'] != to_delete]
                    save('supplier', items)
                    log_activity(st.session_state['user']['username'], 'Hapus Supplier', f"Menghapus supplier {to_delete}")
                    st.success("Supplier dihapus!")
                    st.rerun()
