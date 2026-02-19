import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Daniel Palacios: Análisis Hidrostático", layout="wide")

# --- ESTILOS VISUALES (CSS PERSONALIZADO) ---
def aplicar_estilo():
    estilos = """
    <style>
    .stApp {
        background: linear-gradient(135deg, #ffffff 0%, #e0f2f1 100%);
    }
    [data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.85);
        border-right: 1px solid #d1d5db;
    }
    div[data-testid="metric-container"] {
        background-color: white;
        border: 1px solid #e5e7eb;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    }
    h1 {
        color: #01579B;
    }
    </style>
    """
    st.markdown(estilos, unsafe_allow_html=True)

# --- DATOS TÉCNICOS (PRESA AMALUZA / DANIEL PALACIOS) ---
COTA_CORONA = 1994.0   
ALTURA_ESTRUCTURAL = 170.0 
COTA_CIMENTACION = COTA_CORONA - ALTURA_ESTRUCTURAL # 1824.0 msnm

ANCHO_CORONA = 8.0      
TALUD_AGUAS_ARRIBA = 0.1 
TALUD_AGUAS_ABAJO = 0.7  

COTA_MAX_NORMAL = 1991.0
COTA_MIN_OPERATIVA = 1935.0 
VOLUMEN_MAX = 120.0 # hm3 

# Constantes Físicas
RHO = 1000.0  # kg/m3 (Densidad)
G = 9.81      # m/s2 (Gravedad)
ANCHO_ANALISIS = 10.0 # m (Base proyectada)

def calcular_fisica_cengel(volumen_hm3):
    if volumen_hm3 <= 0:
        return COTA_CIMENTACION, 0, 0, COTA_CIMENTACION, COTA_CIMENTACION
    
    # 1. Relación de Volumen a Altura (Aproximación de Valle)
    ratio = volumen_hm3 / VOLUMEN_MAX
    h_agua = (COTA_MAX_NORMAL - COTA_CIMENTACION) * (ratio**(1/3))
    nivel = COTA_CIMENTACION + h_agua
    
    # --- METODOLOGÍA YUNUS A. ÇENGEL ---
    h_c = h_agua / 2.0
    A = ANCHO_ANALISIS * h_agua
    P_c = RHO * G * h_c
    F_R = P_c * A
    
    I_xxc = (ANCHO_ANALISIS * (h_agua**3)) / 12.0
    y_c = h_c
    y_p_superficie = y_c + (I_xxc / (y_c * A))
    
    cota_cg = nivel - h_c
    cota_cp = nivel - y_p_superficie
    
    return nivel, h_agua, F_R, cota_cg, cota_cp

def main():
    aplicar_estilo()

    st.title("💧 Embalse Daniel Palacios")
    

    # --- CONTROL DE INGRESO NUMÉRICO ---
    with st.sidebar:
        st.header("🎚️ Panel de Control")
        st.markdown("**Ingrese el volumen de agua:**")
        
        # AUMENTO DE PRECISIÓN A 3 DECIMALES
        volumen_input = st.number_input(
            "Volumen Almacenado (hm³):",
            min_value=0.000,
            max_value=VOLUMEN_MAX,
            value=90.000,  
            step=0.100,    
            format="%.3f" 
        )
            
        st.success(f"Volumen ingresado: **{volumen_input:.3f} hm³**")
        
        st.markdown("---")
        st.info(f"**Límites del embalse:**\nMínimo: 0.000 hm³\nMáximo: {VOLUMEN_MAX:.3f} hm³")

    # Cálculos
    nivel, h, F_R, cota_cg, cota_cp = calcular_fisica_cengel(volumen_input)
    
    # UI: Métricas con 3 decimales
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    col1.metric("Nivel (Superficie Libre)", f"{nivel:.3f} msnm")
    col2.metric("Fuerza Resultante ", f"{F_R/1e6:.3f} MN")
    col3.metric("Centro de Presión ", f"{cota_cp:.3f} msnm")

    # --- GRAFICACIÓN ---
    st.markdown("---")
    
    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_alpha(0.0) 
    
    ax.set_facecolor('#E0F7FA') 
    ax.set_ylim(COTA_CIMENTACION - 30, COTA_CORONA + 40)
    
    x_eje = 300 
    x_pie_arriba = x_eje - (ALTURA_ESTRUCTURAL * TALUD_AGUAS_ARRIBA)
    x_pie_abajo = x_eje + ANCHO_CORONA + (ALTURA_ESTRUCTURAL * TALUD_AGUAS_ABAJO)
    
    ax.set_xlim(x_pie_arriba - 150, x_pie_abajo + 150)

    # Entorno 
    ax.add_patch(patches.Rectangle((x_pie_arriba - 500, COTA_CIMENTACION - 50), 1000, 50, facecolor='#4E342E', zorder=1))
    
    # Presa Amaluza 
    presa_coords = [(x_pie_arriba, COTA_CIMENTACION), (x_eje, COTA_CORONA), (x_eje + ANCHO_CORONA, COTA_CORONA), (x_pie_abajo, COTA_CIMENTACION)]
    ax.add_patch(patches.Polygon(presa_coords, closed=True, facecolor='#B0BEC5', edgecolor='#78909C', linewidth=2, zorder=2, label='Muro de Hormigón'))

    if h > 0:
        x_contacto = x_pie_arriba + (h * TALUD_AGUAS_ARRIBA)
        agua_coords = [(x_pie_arriba - 200, COTA_CIMENTACION), (x_pie_arriba, COTA_CIMENTACION), (x_contacto, nivel), (x_pie_arriba - 200, nivel)]
        ax.add_patch(patches.Polygon(agua_coords, closed=True, facecolor='#0277BD', alpha=0.6, zorder=4, label='Volumen de Agua'))
        ax.plot([x_pie_arriba - 200, x_contacto], [nivel, nivel], color='#01579B', linewidth=2, zorder=5)

        h_cp_fondo = cota_cp - COTA_CIMENTACION
        x_cp = x_pie_arriba + (h_cp_fondo * TALUD_AGUAS_ARRIBA)
        
        # Anotación en la gráfica con 3 decimales
        ax.annotate(f"F_R = {F_R/1e6:.3f} MN", xy=(x_cp, cota_cp), xytext=(x_cp - 60, cota_cp),
                    arrowprops=dict(facecolor='#D32F2F', edgecolor='white', shrink=0.05, width=3, headwidth=10),
                    color='#D32F2F', fontweight='bold', fontsize=12, zorder=10,
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#D32F2F", alpha=0.9))
        
        ax.scatter(x_cp, cota_cp, color='#D32F2F', s=100, zorder=10, edgecolors='white', linewidth=2, label='Centro de Presión (y_p)')

    # Referencias Visuales
    ax.axhline(COTA_MAX_NORMAL, color='red', linestyle='--', alpha=0.5, linewidth=1)
    ax.text(x_pie_arriba - 140, COTA_MAX_NORMAL + 2, f"Nivel Máx ({COTA_MAX_NORMAL} m)", color='red', fontsize=9)
    
    ax.set_title("Sección Transversal: Presa Daniel Palacios", fontsize=14, color='#01579B', fontweight='bold')
    ax.set_ylabel("Elevación (m.s.n.m.)")
    ax.legend(loc='upper right')
    ax.grid(True, linestyle=':', alpha=0.3, color='black')
    ax.set_aspect('equal')

    st.pyplot(fig)

if __name__ == "__main__":
    main()