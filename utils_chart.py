import streamlit as st
import pandas as pd

# Blok fungsi untuk merender (membuat dan menampilkan) grafik batang animasi transaksi menggunakan HTML/CSS Native
def render_animated_barchart(df_chart):
    if df_chart.empty:
        st.info("Belum ada data untuk ditampilkan.")
        return
        
    # Group by the date portion to prevent chaotic second-by-second bars, preserving chronological order
    df_chart.index = pd.to_datetime(df_chart.index)
    df_chart = df_chart.groupby(df_chart.index.date).sum()
    df_chart.index = pd.to_datetime(df_chart.index).strftime('%d %b') # e.g. "06 Jun"
    
    dates = df_chart.index.tolist()
    y_in = df_chart['Pembelian'].tolist() if 'Pembelian' in df_chart.columns else [0]*len(df_chart)
    y_out = df_chart['Penjualan'].tolist() if 'Penjualan' in df_chart.columns else [0]*len(df_chart)
    
    max_val = max(max(y_in) if y_in else 0, max(y_out) if y_out else 0)
    if max_val == 0: max_val = 1
    
    html = """
    <div style='background: transparent; border-radius: 20px; padding: 25px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); margin-top: 10px;'>
        <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px;'>
            <h3 style='margin: 0; color: #000000; font-weight: 900; font-size: 18px;'>Analitik Transaksi</h3>
            <div style='display: flex; gap: 15px;'>
                <div style='display: flex; align-items: center; gap: 6px;'>
                    <div style='width: 12px; height: 12px; border-radius: 4px; background: linear-gradient(135deg, #ff6f61, #ff3d00);'></div>
                    <span style='font-size: 12px; font-weight: 700; color: #ff6f61;'>Pembelian</span>
                </div>
                <div style='display: flex; align-items: center; gap: 6px;'>
                    <div style='width: 12px; height: 12px; border-radius: 4px; background: linear-gradient(135deg, #33c4ff, #0066ff);'></div>
                    <span style='font-size: 12px; font-weight: 700; color: #33c4ff;'>Penjualan</span>
                </div>
            </div>
        </div>
        <div style='height: 280px; display: flex; align-items: flex-end; gap: 15px; border-bottom: 2px dashed rgba(212, 175, 55, 0.3); padding-bottom: 10px; position: relative;'>
    """
    
    for i, date in enumerate(dates):
        val_in = y_in[i]
        val_out = y_out[i]
        
        pct_in = (val_in / max_val) * 100
        pct_out = (val_out / max_val) * 100
        
        delay_in = i * 0.05
        delay_out = (i * 0.05) + 0.1
        
        val_in_str = f"Rp {val_in:,.0f}".replace(',', '.')
        val_out_str = f"Rp {val_out:,.0f}".replace(',', '.')
        
        html += f"""
        <div style='flex: 1; display: flex; align-items: flex-end; justify-content: center; gap: 4px; height: 100%; position: relative;' class='chart-group'>
            <div style='width: 100%; max-width: 35px; height: {pct_in}%; background: linear-gradient(to top, #ff6f61, #ff3d00); border-radius: 6px 6px 0 0; position: relative; animation: growUp 0.8s cubic-bezier(0.34, 1.56, 0.64, 1) {delay_in}s backwards; transform-origin: bottom; cursor: pointer; box-shadow: 0 4px 15px rgba(255, 61, 0, 0.2); transition: all 0.3s;' onmouseover="this.style.filter='brightness(1.2)';" onmouseout="this.style.filter='none';">
                <div style='position: absolute; bottom: calc(100% + 8px); left: 50%; transform: translateX(-50%); background: #ffffff; color: #000000; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: 800; opacity: 0; pointer-events: none; border: 1px solid rgba(200,200,200,0.5); transition: 0.3s; white-space: nowrap;' class='tooltip'>{val_in_str}</div>
            </div>
            
            <div style='width: 100%; max-width: 35px; height: {pct_out}%; background: linear-gradient(to top, #33c4ff, #0066ff); border-radius: 6px 6px 0 0; position: relative; animation: growUp 0.8s cubic-bezier(0.34, 1.56, 0.64, 1) {delay_out}s backwards; transform-origin: bottom; cursor: pointer; box-shadow: 0 4px 15px rgba(0, 102, 255, 0.2); transition: all 0.3s;' onmouseover="this.style.filter='brightness(1.2)';" onmouseout="this.style.filter='none';">
                <div style='position: absolute; bottom: calc(100% + 8px); left: 50%; transform: translateX(-50%); background: #ffffff; color: #000000; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: 800; opacity: 0; pointer-events: none; border: 1px solid rgba(200,200,200,0.5); transition: 0.3s; white-space: nowrap;' class='tooltip'>{val_out_str}</div>
            </div>
            
            <div style='position: absolute; top: calc(100% + 15px); left: 50%; transform: translateX(-50%); font-size: 11px; color: #9ca3af; font-weight: 800; white-space: nowrap;'>{date}</div>
        </div>
        """
        
    html += """
        </div>
    </div>
    
    <style>
        @keyframes growUp {
            0% { transform: scaleY(0); }
            100% { transform: scaleY(1); }
        }
        .chart-group > div:hover .tooltip {
            opacity: 1 !important;
            bottom: calc(100% + 12px) !important;
        }
    </style>
    """
    
    # Strip newlines to make it 100% immune to markdown code-block parsing!
    html = html.replace('\n', ' ')
    
    st.markdown(html, unsafe_allow_html=True)
