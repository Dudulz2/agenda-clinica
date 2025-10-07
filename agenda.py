import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import re

ARQUIVO_EXCEL = "agendamentos_template.xlsx"
LOGO_ARQUIVO = "logo_clinica.png"  # coloque sua logo na mesma pasta

# ------------------- Funções -------------------

def carregar_dados():
    if os.path.exists(ARQUIVO_EXCEL):
        return pd.read_excel(ARQUIVO_EXCEL)
    else:
        messagebox.showerror("Erro", f"Arquivo {ARQUIVO_EXCEL} não encontrado!")
        return pd.DataFrame(columns=["Nome", "Data", "Hora", "Serviço", "Telefone", "Observações", "Status"])

def salvar_dados(df):
    df.to_excel(ARQUIVO_EXCEL, index=False)

def atualizar_tabela():
    for i in tree.get_children():
        tree.delete(i)
    for _, linha in dados.iterrows():
        tree.insert("", "end", values=list(linha))

# ------------------- Validação -------------------

def validar_nome(novo_valor):
    return all(c.isalpha() or c.isspace() for c in novo_valor)

def validar_data(novo_valor):
    return re.fullmatch(r"(\d{0,2}/?\d{0,2}/?\d{0,4})?", novo_valor) is not None

def validar_hora(novo_valor):
    return re.fullmatch(r"(\d{0,2}:?\d{0,2})?", novo_valor) is not None

def validar_telefone(novo_valor):
    return novo_valor.isdigit() or novo_valor == ""

def campos_completos():
    nome = entry_nome.get().strip()
    data = entry_data.get().strip()
    hora = entry_hora.get().strip()
    if not nome or not data or not hora:
        messagebox.showwarning("Erro", "Preencha pelo menos Nome, Data e Hora!")
        return False
    # Confere formato completo
    if not re.fullmatch(r"[A-Za-zÀ-ú ]+", nome):
        messagebox.showwarning("Erro", "O nome deve conter apenas letras.")
        return False
    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", data):
        messagebox.showwarning("Erro", "A data deve estar no formato DD/MM/AAAA.")
        return False
    if not re.fullmatch(r"\d{2}:\d{2}", hora):
        messagebox.showwarning("Erro", "A hora deve estar no formato HH:MM.")
        return False
    if entry_tel.get() and not re.fullmatch(r"\d{10,11}", entry_tel.get()):
        messagebox.showwarning("Erro", "O telefone deve conter apenas números (10 ou 11 dígitos).")
        return False
    return True

# ------------------- Funções principais -------------------

def adicionar():
    global dados
    if not campos_completos():
        return
    novo = {
        "Nome": entry_nome.get().strip(),
        "Data": entry_data.get().strip(),
        "Hora": entry_hora.get().strip(),
        "Serviço": entry_servico.get().strip(),
        "Telefone": entry_tel.get().strip(),
        "Observações": entry_obs.get().strip(),
        "Status": entry_status.get().strip()
    }
    dados = dados._append(novo, ignore_index=True)
    salvar_dados(dados)
    atualizar_tabela()
    limpar_campos()

def remover():
    global dados
    selecionado = tree.selection()
    if not selecionado:
        messagebox.showinfo("Aviso", "Selecione um agendamento para remover.")
        return
    indice = tree.index(selecionado)
    dados = dados.drop(dados.index[indice])
    dados.reset_index(drop=True, inplace=True)
    salvar_dados(dados)
    atualizar_tabela()

def limpar_campos():
    entry_nome.delete(0, tk.END)
    entry_data.delete(0, tk.END)
    entry_hora.delete(0, tk.END)
    entry_servico.delete(0, tk.END)
    entry_tel.delete(0, tk.END)
    entry_obs.delete(0, tk.END)
    entry_status.delete(0, tk.END)

# ------------------- Interface -------------------

janela = tk.Tk()
janela.title("Clínica Revitalis - Sistema de Agendamentos")
janela.geometry("1000x650")
janela.configure(bg="#E8F1FA")

# Frame topo
frame_top = tk.Frame(janela, bg="#1E90FF", height=120)
frame_top.pack(fill="x")

# Logo e nome
if os.path.exists(LOGO_ARQUIVO):
    logo_img = Image.open(LOGO_ARQUIVO)
    logo_img = logo_img.resize((100, 100))
    logo_tk = ImageTk.PhotoImage(logo_img)
    logo_label = tk.Label(frame_top, image=logo_tk, bg="#1E90FF")
    logo_label.image = logo_tk
    logo_label.pack(side="left", padx=20, pady=10)

tk.Label(frame_top, text="Revitalis", bg="#1E90FF", fg="white",
         font=("Arial Black", 28, "bold")).pack(side="left", padx=10, pady=30)

# Frame campos
frame_campos = tk.Frame(janela, bg="#E8F1FA")
frame_campos.pack(pady=15)

# Registro de validação
vcmd_nome = (janela.register(validar_nome), "%P")
vcmd_data = (janela.register(validar_data), "%P")
vcmd_hora = (janela.register(validar_hora), "%P")
vcmd_tel = (janela.register(validar_telefone), "%P")

def criar_label(texto, linha, coluna):
    tk.Label(frame_campos, text=texto, bg="#E8F1FA", fg="#1E3A8A",
             font=("Arial", 10, "bold")).grid(row=linha, column=coluna*2, sticky="w", padx=10, pady=3)

def criar_entry(linha, coluna, validate=None):
    e = tk.Entry(frame_campos, width=30, bd=2, relief="solid", validate="key", validatecommand=validate)
    e.grid(row=linha, column=coluna*2+1, pady=3)
    return e

# Campos com validação
criar_label("Nome:", 0, 0)
entry_nome = criar_entry(0, 0, vcmd_nome)

criar_label("Data (DD/MM/AAAA):", 1, 0)
entry_data = criar_entry(1, 0, vcmd_data)

criar_label("Hora (HH:MM):", 2, 0)
entry_hora = criar_entry(2, 0, vcmd_hora)

criar_label("Serviço:", 3, 0)
entry_servico = criar_entry(3, 0)

criar_label("Telefone:", 4, 0)
entry_tel = criar_entry(4, 0, vcmd_tel)

criar_label("Observações:", 5, 0)
entry_obs = criar_entry(5, 0)
criar_label("Status:", 6, 0)
entry_status = criar_entry(6, 0)

# Botões
frame_botoes = tk.Frame(janela, bg="#E8F1FA")
frame_botoes.pack(pady=10)

def criar_botao(texto, comando, cor):
    return tk.Button(frame_botoes, text=texto, command=comando,
                     bg=cor, fg="white", font=("Arial", 10, "bold"),
                     width=15, relief="flat", padx=10, pady=5)

criar_botao("Adicionar", adicionar, "#28A745").grid(row=0, column=0, padx=10)
criar_botao("Remover", remover, "#DC3545").grid(row=0, column=1, padx=10)
criar_botao("Limpar Campos", limpar_campos, "#007BFF").grid(row=0, column=2, padx=10)

# Tabela
frame_tabela = tk.Frame(janela)
frame_tabela.pack(pady=20)

colunas = ["Nome", "Data", "Hora", "Serviço", "Telefone", "Observações", "Status"]
tree = ttk.Treeview(frame_tabela, columns=colunas, show="headings", height=15)

for col in colunas:
    tree.heading(col, text=col)
    tree.column(col, width=130)

tree.pack()

# Estilo tabela
style = ttk.Style()
style.configure("Treeview.Heading", background="#1E90FF", foreground="white", font=("Arial", 10, "bold"))
style.configure("Treeview", font=("Arial", 9))

# ------------------- Dados -------------------
dados = carregar_dados()
atualizar_tabela()

janela.mainloop()
