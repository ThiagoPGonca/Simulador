
import tkinter as tk
from tkinter import ttk, messagebox

# Import domain and simulation packages
try:
    from Insumos.Recursos import RecursoHumano, RecursoFisico
    from Insumos.Atividade import Atividade
    from Insumos.Rotina import Rotina
    from Simulacao import SimRunner
except Exception as e:
    raise SystemExit("Erro ao importar pacotes Insumo/Simulacao. Verifique a estrutura de pastas.\n" + str(e))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulador de Rotinas (SimPy) - Interface simples")
        self.geometry("980x640")

        # Estado: repositórios em memória
        self.recursos = []        # [RecursoHumano/RecursoFisico]
        self.atividades = []      # [Atividade]
        self.rotina = None        # Rotina

        self._build_ui()

    def _build_ui(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True)

        self.frame_recursos = ttk.Frame(nb, padding=8)
        self.frame_atividades = ttk.Frame(nb, padding=8)
        self.frame_rotina = ttk.Frame(nb, padding=8)

        nb.add(self.frame_recursos, text="Recursos")
        nb.add(self.frame_atividades, text="Atividades")
        nb.add(self.frame_rotina, text="Rotina & Simulação")

        self._build_tab_recursos(self.frame_recursos)
        self._build_tab_atividades(self.frame_atividades)
        self._build_tab_rotina(self.frame_rotina)

    # ---------------------- TAB RECURSOS ----------------------
    def _build_tab_recursos(self, root):
        # Tipo de recurso
        tipo_var = tk.StringVar(value="HUMANO")
        self._rec_tipo_var = tipo_var

        frm_top = ttk.LabelFrame(root, text="Novo recurso")
        frm_top.pack(fill="x", pady=5)

        frm_tipo = ttk.Frame(frm_top)
        frm_tipo.pack(fill="x", pady=4)
        ttk.Label(frm_tipo, text="Tipo:").pack(side="left")
        ttk.Radiobutton(frm_tipo, text="Humano", value="HUMANO", variable=tipo_var, command=self._on_tipo_change).pack(side="left", padx=5)
        ttk.Radiobutton(frm_tipo, text="Físico", value="FISICO", variable=tipo_var, command=self._on_tipo_change).pack(side="left", padx=5)

        # Campos comuns
        frm_common = ttk.Frame(frm_top)
        frm_common.pack(fill="x", pady=4)
        ttk.Label(frm_common, text="Nome:").grid(row=0, column=0, sticky="w")
        self._rec_nome = ttk.Entry(frm_common, width=28)
        self._rec_nome.grid(row=0, column=1, sticky="w", padx=4)

        ttk.Label(frm_common, text="Custo/h (R$):").grid(row=0, column=2, sticky="w", padx=(20,0))
        self._rec_custo = ttk.Entry(frm_common, width=10)
        self._rec_custo.grid(row=0, column=3, sticky="w", padx=4)

        # Específicos humano
        self._frm_hum = ttk.Frame(frm_top)
        self._frm_hum.pack(fill="x", pady=4)
        ttk.Label(self._frm_hum, text="Headcount:").grid(row=0, column=0, sticky="w")
        self._hum_head = ttk.Entry(self._frm_hum, width=8)
        self._hum_head.grid(row=0, column=1, sticky="w", padx=4)
        ttk.Label(self._frm_hum, text="Skills (opcional, sep. por vírgula):").grid(row=0, column=2, sticky="w", padx=(20,0))
        self._hum_skills = ttk.Entry(self._frm_hum, width=40)
        self._hum_skills.grid(row=0, column=3, sticky="w", padx=4)

        # Específicos físico
        self._frm_fis = ttk.Frame(frm_top)
        # começa oculto até trocar tipo
        ttk.Label(self._frm_fis, text="Unidades:").grid(row=0, column=0, sticky="w")
        self._fis_units = ttk.Entry(self._frm_fis, width=8)
        self._fis_units.grid(row=0, column=1, sticky="w", padx=4)

        ttk.Label(self._frm_fis, text="Setup por lote (R$):").grid(row=0, column=2, sticky="w", padx=(20,0))
        self._fis_setup = ttk.Entry(self._frm_fis, width=10)
        self._fis_setup.grid(row=0, column=3, sticky="w", padx=4)

        ttk.Label(self._frm_fis, text="Custo por uso (R$):").grid(row=0, column=4, sticky="w", padx=(20,0))
        self._fis_uso = ttk.Entry(self._frm_fis, width=10)
        self._fis_uso.grid(row=0, column=5, sticky="w", padx=4)

        # Botões
        frm_btn = ttk.Frame(frm_top)
        frm_btn.pack(fill="x", pady=6)
        ttk.Button(frm_btn, text="Adicionar recurso", command=self._add_recurso).pack(side="left")
        ttk.Button(frm_btn, text="Remover selecionado", command=self._del_recurso).pack(side="left", padx=8)

        # Lista de recursos
        frm_list = ttk.LabelFrame(root, text="Recursos criados")
        frm_list.pack(fill="both", expand=True, pady=6)
        self._lst_recursos = tk.Listbox(frm_list, height=10)
        self._lst_recursos.pack(fill="both", expand=True, padx=6, pady=6)

        # Estado inicial
        self._on_tipo_change()

    def _on_tipo_change(self):
        if self._rec_tipo_var.get() == "HUMANO":
            self._frm_fis.pack_forget()
            self._frm_hum.pack(fill="x", pady=4)
        else:
            self._frm_hum.pack_forget()
            self._frm_fis.pack(fill="x", pady=4)

    def _add_recurso(self):
        try:
            nome = self._rec_nome.get().strip()
            custo = float(self._rec_custo.get().strip() or 0.0)
            if not nome:
                messagebox.showwarning("Atenção", "Informe um nome para o recurso.")
                return

            if self._rec_tipo_var.get() == "HUMANO":
                head = int(self._hum_head.get().strip() or 1)
                skills = [s.strip() for s in self._hum_skills.get().split(",") if s.strip()]
                r = RecursoHumano(nome, custo_base_hora=custo, headcount=head, skills=skills)
            else:
                units = int(self._fis_units.get().strip() or 1)
                setup = float(self._fis_setup.get().strip() or 0.0)
                uso = float(self._fis_uso.get().strip() or 0.0)
                r = RecursoFisico(nome, custo_base_hora=custo, unidades=units,
                                  custo_setup_por_lote=setup, custo_por_uso_unico=uso)

            self.recursos.append(r)
            self._refresh_recursos_list()
            self._clear_recursos_inputs()

        except ValueError:
            messagebox.showerror("Erro", "Valores inválidos para custo/capacidade.")

    def _del_recurso(self):
        idx = self._lst_recursos.curselection()
        if not idx:
            return
        pos = idx[0]
        rec = self.recursos.pop(pos)
        # remover de atividades que o referenciam
        for a in self.atividades:
            a.recursos = [(r, q) for (r, q) in a.get_recursos() if r is not rec]
        self._refresh_recursos_list()
        self._refresh_atividades_list()

    def _refresh_recursos_list(self):
        self._lst_recursos.delete(0, tk.END)
        for r in self.recursos:
            if isinstance(r, RecursoHumano):
                txt = f"[Humano] {r.get_nome()} | custo/h R${r.get_custo_base_hora():.2f} | headcount={r.get_headcount()}"
            else:
                txt = f"[Físico] {r.get_nome()} | custo/h R${r.get_custo_base_hora():.2f} | unidades={r.get_unidades()} | setup={r.get_custo_setup_por_lote():.2f} | uso={r.get_custo_por_uso_unico():.2f}"
            self._lst_recursos.insert(tk.END, txt)

    def _clear_recursos_inputs(self):
        self._rec_nome.delete(0, tk.END)
        self._rec_custo.delete(0, tk.END)
        self._hum_head.delete(0, tk.END)
        self._hum_skills.delete(0, tk.END)
        self._fis_units.delete(0, tk.END)
        self._fis_setup.delete(0, tk.END)
        self._fis_uso.delete(0, tk.END)

    # ---------------------- TAB ATIVIDADES ----------------------
    def _build_tab_atividades(self, root):
        frm_top = ttk.LabelFrame(root, text="Nova atividade")
        frm_top.pack(fill="x", pady=5)

        ttk.Label(frm_top, text="Nome:").grid(row=0, column=0, sticky="w")
        self._at_nome = ttk.Entry(frm_top, width=28)
        self._at_nome.grid(row=0, column=1, sticky="w", padx=4)

        ttk.Label(frm_top, text="Tempo (min):").grid(row=0, column=2, sticky="w", padx=(20,0))
        self._at_tempo = ttk.Entry(frm_top, width=8)
        self._at_tempo.grid(row=0, column=3, sticky="w", padx=4)

        ttk.Label(frm_top, text="Usos por lote (opcional):").grid(row=0, column=4, sticky="w", padx=(20,0))
        self._at_usos = ttk.Entry(frm_top, width=8)
        self._at_usos.grid(row=0, column=5, sticky="w", padx=4)

        # Recursos da atividade
        frm_rec = ttk.LabelFrame(root, text="Recursos da atividade")
        frm_rec.pack(fill="x", pady=6)
        ttk.Label(frm_rec, text="Recurso:").grid(row=0, column=0, sticky="w")
        self._at_rec_combo = ttk.Combobox(frm_rec, values=[], state="readonly", width=40)
        self._at_rec_combo.grid(row=0, column=1, sticky="w", padx=4)

        ttk.Label(frm_rec, text="Quantidade:").grid(row=0, column=2, sticky="w", padx=(20,0))
        self._at_rec_qtd = ttk.Entry(frm_rec, width=8)
        self._at_rec_qtd.grid(row=0, column=3, sticky="w", padx=4)

        ttk.Button(frm_rec, text="Adicionar recurso à atividade", command=self._add_recurso_to_activity).grid(row=0, column=4, sticky="w", padx=10)

        self._lst_at_recursos = tk.Listbox(frm_rec, height=4)
        self._lst_at_recursos.grid(row=1, column=0, columnspan=5, sticky="nsew", padx=6, pady=6)
        frm_rec.grid_columnconfigure(1, weight=1)

        ttk.Button(frm_rec, text="Remover recurso selecionado", command=self._del_recurso_from_activity).grid(row=2, column=0, sticky="w", padx=6, pady=4)

        # Dependências
        frm_dep = ttk.LabelFrame(root, text="Dependências da atividade (opcional)")
        frm_dep.pack(fill="x", pady=6)
        self._lst_dep = tk.Listbox(frm_dep, selectmode="multiple", height=5)
        self._lst_dep.pack(fill="both", expand=True, padx=6, pady=6)

        # Botões de atividade
        frm_btn = ttk.Frame(root)
        frm_btn.pack(fill="x", pady=6)
        ttk.Button(frm_btn, text="Criar atividade", command=self._add_atividade).pack(side="left")
        ttk.Button(frm_btn, text="Remover selecionada", command=self._del_atividade).pack(side="left", padx=8)

        # Lista geral de atividades
        frm_list = ttk.LabelFrame(root, text="Atividades criadas")
        frm_list.pack(fill="both", expand=True, pady=6)
        self._lst_atividades = tk.Listbox(frm_list, height=10)
        self._lst_atividades.pack(fill="both", expand=True, padx=6, pady=6)

        self._refresh_rec_combo()
        self._refresh_dep_list()

    def _refresh_rec_combo(self):
        nomes = [r.get_nome() for r in self.recursos]
        self._at_rec_combo["values"] = nomes

    def _refresh_dep_list(self):
        self._lst_dep.delete(0, tk.END)
        for a in self.atividades:
            self._lst_dep.insert(tk.END, a.get_nome())

    def _add_recurso_to_activity(self):
        nome = self._at_rec_combo.get().strip()
        if not nome:
            messagebox.showwarning("Atenção", "Selecione um recurso.")
            return
        try:
            qtd = int(self._at_rec_qtd.get().strip() or 1)
        except ValueError:
            messagebox.showerror("Erro", "Quantidade inválida.")
            return

        rec = next((r for r in self.recursos if r.get_nome() == nome), None)
        if not rec:
            messagebox.showerror("Erro", "Recurso não encontrado.")
            return

        self._lst_at_recursos.insert(tk.END, f"{nome} x {qtd}")

    def _del_recurso_from_activity(self):
        idx = self._lst_at_recursos.curselection()
        if not idx:
            return
        self._lst_at_recursos.delete(idx[0])

    def _add_atividade(self):
        try:
            nome = self._at_nome.get().strip()
            if not nome:
                messagebox.showwarning("Atenção", "Informe o nome da atividade.")
                return
            tempo = float(self._at_tempo.get().strip() or 0.0)
            if tempo <= 0:
                messagebox.showwarning("Atenção", "Tempo (min) deve ser > 0.")
                return
            usos = int(self._at_usos.get().strip() or 0)

            a = Atividade(nome, tempo_min=tempo, usos_por_lote=usos)

            # recursos
            for i in range(self._lst_at_recursos.size()):
                linha = self._lst_at_recursos.get(i)
                # formato "Nome x Q"
                if " x " in linha:
                    n, q = linha.split(" x ")
                    q = int(q)
                    rec = next((r for r in self.recursos if r.get_nome() == n), None)
                    if rec:
                        a.adicionar_recurso(rec, q)

            # dependências (nome -> objeto)
            sel = self._lst_dep.curselection()
            for idx in sel:
                dep_nome = self._lst_dep.get(idx)
                dep_obj = next((x for x in self.atividades if x.get_nome() == dep_nome), None)
                if dep_obj and dep_obj is not a:
                    a.adicionar_dependencia(dep_obj)

            self.atividades.append(a)
            self._refresh_atividades_list()
            self._refresh_dep_list()
            self._clear_atividade_inputs()

        except ValueError:
            messagebox.showerror("Erro", "Verifique os campos numéricos (tempo/usos).")

    def _del_atividade(self):
        idx = self._lst_atividades.curselection()
        if not idx:
            return
        pos = idx[0]
        at = self.atividades.pop(pos)
        # remover como dependência de outras
        for a in self.atividades:
            a.dependencias = [d for d in a.get_dependencias() if d is not at]
        self._refresh_atividades_list()
        self._refresh_dep_list()

    def _refresh_atividades_list(self):
        self._lst_atividades.delete(0, tk.END)
        for a in self.atividades:
            recs = ", ".join([f"{r.get_nome()} x {q}" for r, q in a.get_recursos()])
            deps = ", ".join([d.get_nome() for d in a.get_dependencias()])
            self._lst_atividades.insert(tk.END, f"{a.get_nome()} | t={a.get_tempo_min()}min | recursos=[{recs}] | deps=[{deps}]")

    def _clear_atividade_inputs(self):
        self._at_nome.delete(0, tk.END)
        self._at_tempo.delete(0, tk.END)
        self._at_usos.delete(0, tk.END)
        self._lst_at_recursos.delete(0, tk.END)

    # ---------------------- TAB ROTINA ----------------------
    def _build_tab_rotina(self, root):
        frm_top = ttk.LabelFrame(root, text="Rotina")
        frm_top.pack(fill="x", pady=5)

        ttk.Label(frm_top, text="Nome da rotina:").grid(row=0, column=0, sticky="w")
        self._rot_nome = ttk.Entry(frm_top, width=40)
        self._rot_nome.grid(row=0, column=1, sticky="w", padx=6)

        ttk.Button(frm_top, text="Criar/Atualizar rotina com TODAS as atividades", command=self._build_rotina).grid(row=0, column=2, padx=10)

        # Simulação
        frm_sim = ttk.LabelFrame(root, text="Simulação")
        frm_sim.pack(fill="x", pady=6)

        ttk.Button(frm_sim, text="Rodar simulação", command=self._run_sim).pack(side="left", padx=6, pady=6)
        ttk.Button(frm_sim, text="Mostrar custos estáticos", command=self._show_costs).pack(side="left", padx=6)

        # Resultados
        frm_out = ttk.LabelFrame(root, text="Resultados")
        frm_out.pack(fill="both", expand=True, pady=6)
        self._txt_out = tk.Text(frm_out, wrap="word")
        self._txt_out.pack(fill="both", expand=True, padx=6, pady=6)

    def _build_rotina(self):
        nome = self._rot_nome.get().strip() or "Rotina"
        self.rotina = Rotina(nome)
        for a in self.atividades:
            self.rotina.adicionar_atividade(a)
        messagebox.showinfo("Rotina", f"Rotina '{nome}' criada/atualizada com {len(self.atividades)} atividades.")

    def _run_sim(self):
        if not self.rotina:
            self._build_rotina()
        if not self.rotina.get_atividades():
            messagebox.showwarning("Atenção", "Crie atividades antes de simular.")
            return
        try:
            runner = SimRunner(self.rotina)
            makespan = runner.run()
            util = runner.report_utilization()
            waits = runner.report_activity_waits()

            self._txt_out.delete("1.0", tk.END)
            self._txt_out.insert(tk.END, f"Makespan (min): {makespan:.2f}\n\n")
            self._txt_out.insert(tk.END, "Utilização por recurso:\n")
            for nome, u in util.items():
                self._txt_out.insert(tk.END, f"  - {nome}: {u:.2%}\n")
            self._txt_out.insert(tk.END, "\nTempo de espera por atividade (min):\n")
            for nome, w in waits.items():
                self._txt_out.insert(tk.END, f"  - {nome}: {w:.2f}\n")

        except Exception as e:
            messagebox.showerror("Erro na simulação", str(e))

    def _show_costs(self):
        if not self.rotina:
            self._build_rotina()
        total = self.rotina.custo_total()
        self._txt_out.delete("1.0", tk.END)
        self._txt_out.insert(tk.END, f"Custo total (estático, sem relógio): R$ {total:.2f}\n")
        self._txt_out.insert(tk.END, "Custos por atividade (sem dependências):\n")
        for a in self.rotina.get_atividades():
            c = a.custo_total(incluir_dependencias=False)
            self._txt_out.insert(tk.END, f"  - {a.get_nome()}: R$ {c:.2f}\n")


if __name__ == "__main__":
    App().mainloop()
