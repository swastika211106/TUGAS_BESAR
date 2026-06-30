import streamlit as st
import pandas as pd
import datetime
from utils import load, save, next_id, update_stock, log_activity

def show():
    st.title("Barang Masuk (Pembelian)")
    
    # Memuat data riwayat barang masuk, inventaris, supplier, dan kategori dari database
    items = load('barang_masuk')
    inventory = load('inventory')
    
    search_query = st.text_input("🔍 Cari Data Barang Masuk (Ketik ID, Kode, Nama Barang atau Supplier...)", key="search_bm_top").lower()
    st.markdown("<br>", unsafe_allow_html=True)
    suppliers = [f"{s['supplierId']} - {s['name']}" for s in load('supplier')]
    kategori_list = [k['name'] for k in load('kategori')]

    # Blok form input untuk mencatat transaksi pembelian (barang masuk) baru
    # User dapat memilih tipe: barang sudah ada di master atau mendaftarkan barang baru
    with st.expander("Catat Barang Masuk", expanded=True):
        is_new = st.radio("Tipe Transaksi:", ["Barang Sudah Ada di Master", "Barang Baru (Didaftarkan ke Master)"], horizontal=True)
        
        with st.form("form_bm"):
            if is_new == "Barang Baru (Didaftarkan ke Master)":
                st.info("Informasi ini akan ditambahkan otomatis ke tabel Master Barang.")
                b_code_input = st.text_input("Kode Barang / Barcode (Kosongkan untuk otomatis)")
                b_name = st.text_input("Nama Barang Baru")
                b_cat = st.selectbox("Kategori", options=kategori_list if kategori_list else [""])
                b_unit = st.text_input("Satuan (Pcs, Box, dll)", value="Pcs")
                b_choice = None
            else:
                inv_options = {f"{i['code']} - {i['name']}": i for i in inventory}
                b_choice = st.selectbox("Pilih Barang (Ketik/Scan Barcode disini)", options=[""] + list(inv_options.keys()))
                b_code = inv_options[b_choice]['code'] if b_choice else None
                b_name = inv_options[b_choice]['name'] if b_choice else None

            supplier = st.selectbox("Supplier", options=[""] + suppliers)
            qty = st.number_input("Jumlah (Qty)", min_value=1, step=1)
            date = st.date_input("Tanggal", datetime.date.today())
            b_buy = st.number_input("Harga Beli (Satuan)", min_value=0.0, step=1000.0)
            b_sell = st.number_input("Harga Jual (Satuan)", min_value=0.0, step=1000.0)
            
            submit = st.form_submit_button("Simpan Transaksi")
            if submit:
                if (is_new == "Barang Baru (Didaftarkan ke Master)" and not b_name) or (is_new == "Barang Sudah Ada di Master" and not b_choice):
                    st.error("Pilih atau isi nama barang!")
                else:
                    if is_new == "Barang Baru (Didaftarkan ke Master)":
                        # Membuat kode barang baru unik secara otomatis jika tidak diisi manual
                        c = b_code_input.strip() if b_code_input else ""
                        codes = [i['code'] for i in inventory]
                        if not c:
                            c = f"BRG{len(inventory)+1:03d}"
                            while c in codes:
                                c = f"BRG{int(c[3:])+1:03d}"
                        elif c in codes:
                            st.error("Kode / Barcode sudah terdaftar di Master Barang!")
                            st.stop()
                        
                        inv_item = {
                            'id': next_id(inventory), 'code': c, 'name': b_name, 'category': b_cat,
                            'stock': 0, 'unit': b_unit, 'buyPrice': b_buy, 'sellPrice': b_sell
                        }
                        inventory.append(inv_item)
                        save('inventory', inventory)
                        b_code = c
                    else:
                        # Update harga di inventory master
                        for inv in inventory:
                            if inv['code'] == b_code:
                                inv['buyPrice'] = b_buy
                                inv['sellPrice'] = b_sell
                                break
                        save('inventory', inventory)

                    # Membuat ID transaksi unik secara otomatis dengan format TRXxxx
                    n = len(items) + 1
                    t_ids = [i['transactionId'] for i in items]
                    t_id = f"TRX{n:03d}"
                    while t_id in t_ids:
                        n += 1
                        t_id = f"TRX{n:03d}"
                        
                    new_item = {
                        'id': next_id(items),
                        'transactionId': t_id,
                        'itemCode': b_code,
                        'itemName': b_name,
                        'supplier': supplier,
                        'quantity': qty,
                        'date': str(date),
                        'buyPrice': b_buy,
                        'sellPrice': b_sell
                    }
                    items.append(new_item)
                    save('barang_masuk', items)
                    
                    # Menyimpan transaksi, menambah stok, dan mencatat aktivitas ke log audit
                    # Update stok
                    update_stock(b_code, qty, 'in')
                    log_activity(st.session_state['user']['username'], 'Transaksi Masuk', f"Membeli {qty} {b_name} dari {supplier}")
                    
                    # Menampilkan notifikasi sukses dan memuat ulang (refresh) halaman agar data terbaru langsung muncul
                    st.success("Transaksi berhasil dicatat!")
                    st.rerun()

    # Mengecek apakah ada riwayat transaksi
    if items:
        # Menyiapkan variabel untuk menampung seluruh data transaksi yang ada
        filtered_items = items
        
        # Jika pengguna memasukkan kata kunci di kotak pencarian
        if search_query:
            # Menyaring (filter) data dengan mencocokkan kata kunci ke ID Transaksi, Kode Barang, Nama Barang, atau Supplier
            filtered_items = [i for i in items if search_query in str(i.get('transactionId', '')).lower() or search_query in str(i.get('itemCode', '')).lower() or search_query in str(i.get('itemName', '')).lower() or search_query in str(i.get('supplier', '')).lower()]
            
        # Jika hasil penyaringan kosong (tidak ada data yang cocok dengan pencarian)
        if not filtered_items:
            st.info("Pencarian tidak menemukan hasil.")
        else:
            # Menyiapkan dictionary (cols) untuk menerjemahkan atribut database ke judul header tabel berbahasa Indonesia
            cols = {
                "transactionId": "ID Transaksi",
                "itemCode": "Kode",
                "itemName": "Barang",
                "supplier": "Supplier",
                "quantity": "Qty",
                "date": "Tanggal",
                "buyPrice": "Harga Beli",
                "sellPrice": "Harga Jual"
            }
            # Memanggil fungsi pembuat tabel animasi dan mengirimkan data (filtered_items) beserta format kolomnya (cols)
            from utils_table import render_animated_table
            render_animated_table(filtered_items, cols)
        
        role = st.session_state['user']['role'].lower()
        st.markdown("### Aksi Transaksi")
        colA, colB = st.columns(2)
        
        # Blok cetak invoice: user memilih transaksi lalu bisa mengunduh invoice dalam format PDF
        with colA:
            st.markdown("#### 🖨️ Cetak Invoice")
            print_opts = {f"{i['transactionId']} - {i['itemName']} ({i['quantity']} qty)": i for i in items}
            to_print_label = st.selectbox("Pilih Transaksi untuk Dicetak", options=[""] + list(print_opts.keys()), key="print_in")
            if to_print_label:
                trx_data = print_opts[to_print_label]
                from utils_export import generate_invoice_pdf
                pdf_bytes = generate_invoice_pdf(trx_data, 'Masuk')
                st.download_button(
                    label="📥 Unduh Invoice (PDF)",
                    data=pdf_bytes,
                    file_name=f"Invoice_Pembelian_{trx_data['transactionId']}.pdf",
                    mime="application/pdf",
                    type="primary"
                )
                
        # Blok pembatalan transaksi (hanya admin/manajemen): mengembalikan stok dan menghapus data transaksi
        if role in ['admin', 'manajemen']:
            with colB:
                st.markdown("#### ❌ Batalkan Transaksi")
                del_opts = {f"{i['transactionId']} - {i['itemName']} ({i['quantity']} qty)": i['transactionId'] for i in items}
                to_delete_label = st.selectbox("Batalkan Transaksi", options=[""] + list(del_opts.keys()), key="del_in")
                if st.button("Batalkan"):
                    if to_delete_label:
                        to_delete = del_opts[to_delete_label]
                        item = next((i for i in items if i['transactionId'] == to_delete), None)
                        if item:
                            update_stock(item['itemCode'], -int(item['quantity']), 'in')
                            items = [i for i in items if i['transactionId'] != to_delete]
                            save('barang_masuk', items)
                            log_activity(st.session_state['user']['username'], 'Batal Transaksi Masuk', f"Membatalkan transaksi {to_delete}")
                            st.success("Transaksi dibatalkan!")
                            st.rerun()
