import streamlit as st
import time

def render_animated_table(data_list, columns, title="Data"):
    if not data_list:
        st.info("Belum ada data tersedia.")
        return
        
    # We use Streamlit columns to create a grid-like layout
    # Depending on how many columns we want per row. 3 is usually good.
    cols_per_row = 3
    
    # Simulate a tiny loading animation for that "dynamic" feel without HTML
    with st.spinner("Memuat data..."):
        time.sleep(0.1)
        
    for i in range(0, len(data_list), cols_per_row):
        row_items = data_list[i:i+cols_per_row]
        st_cols = st.columns(cols_per_row)
        
        for col_obj, item in zip(st_cols, row_items):
            with col_obj:
                # We use st.container with a border in newer Streamlit, 
                # but to be safe we can use st.expander or just a simple container
                # actually st.info / st.success acts like a colored card!
                
                st.markdown('''
                <style>
                .luxury-card {
                    background: rgba(255, 255, 255, 0.95); 
                    padding: 20px; 
                    border-radius: 12px; 
                    border-left: 6px solid #000000; 
                    box-shadow: 0 4px 15px rgba(0,0,0,0.05); 
                    border: 1px solid rgba(0, 0, 0, 0.1); 
                    margin-bottom: 15px;
                    transition: all 0.3s ease;
                }
                .luxury-card:hover {
                    transform: translateY(-5px);
                    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
                    border-color: rgba(0, 0, 0, 0.3);
                }
                </style>
                ''', unsafe_allow_html=True)
                
                md_text = f"<div class='luxury-card'>"
                for idx, (key, label) in enumerate(columns.items()):
                    val = item.get(key, "-")
                    if isinstance(val, (int, float)) and any(x in key.lower() for x in ["price", "total"]):
                        val = f"Rp {val:,.0f}".replace(",", ".")
                        
                    if idx == 0:
                        md_text += f"<div style='background: #ffffff; padding: 10px 15px; border-radius: 10px; border: 1px solid rgba(0, 0, 0, 0.1); margin-bottom: 15px;'><span style='background: #000000; color: #ffffff; padding: 3px 8px; border-radius: 6px; font-size: 13px; font-weight: bold;'>📌 {label}</span> <span style='font-size: 16px; font-weight: 900; color: #000000; margin-left: 8px;'>{val}</span></div>"
                    else:
                        md_text += f"<div style='display: flex; justify-content: space-between; border-bottom: 1px dashed rgba(0, 0, 0, 0.1); padding: 6px 0;'><span style='color: #666666; font-size: 12px; font-weight: 900; text-transform: uppercase;'>{label}</span><span style='color: #333333; font-weight: 700; font-size: 14px;'>{val}</span></div>"
                md_text += "</div>"
                
                # Replace newlines to be completely safe from markdown parsing
                md_text = md_text.replace('\n', ' ')
                st.markdown(md_text, unsafe_allow_html=True)
