class Atividade:

    def __init__(self, nome, tempo_min, usos_por_lote=1):
        self.nome = nome
        self.tempo_min = float(tempo_min) #tempo da atividade em minutos
        self.usos_por_lote = int(usos_por_lote)
        self.recursos = []       # [(RecursoBase, qtd), ...]
        self.dependencias = []   # [Atividade, ...]

    # --------- Getters / Setters ---------
    def get_nome(self):
        return self.nome

    def set_nome(self, novo_nome):
        self.nome = novo_nome

    def get_tempo_min(self):
        return self.tempo_min

    def set_tempo_min(self, novo_tempo_min):
        self.tempo_min = float(novo_tempo_min)

    def get_usos_por_lote(self):
        return self.usos_por_lote

    def set_usos_por_lote(self, novo_usos):
        self.usos_por_lote = int(novo_usos)

    def get_recursos(self):
        return list(self.recursos)

    def get_dependencias(self):
        return list(self.dependencias)

    # --------- Operações principais ---------
    def adicionar_recurso(self, recurso, quantidade_necessaria=1):
        """
        Adiciona um par (recurso, quantidade).
        """
        if quantidade_necessaria <= 0:
            raise ValueError("Quantidade de recurso deve ser > 0")
        self.recursos.append((recurso, int(quantidade_necessaria)))

    def adicionar_dependencia(self, outra_atividade):
        """
        Registra que esta atividade depende da 'outra_atividade'.
        """
        if outra_atividade is self:
            raise ValueError("Uma atividade não pode depender de si mesma.")
        if outra_atividade not in self.dependencias:
            self.dependencias.append(outra_atividade)

    def custo_total(self, incluir_dependencias=True, _visitados=None):
        """
        Calcula o custo desta atividade:
        - Custo por tempo (hora) para cada recurso usado.
        - Custo por uso (setup/ciclo) para recursos físicos.
        Se incluir_dependencias=True, soma custos das dependências (evita ciclos).
        """
        if _visitados is None:
            _visitados = set()
        if id(self) in _visitados:
            return 0.0
        _visitados.add(id(self))

        horas = self.tempo_min / 60.0
        custo = 0.0

        # custo por tempo e por uso
        for recurso, qtd in self.recursos:
            custo += recurso.custo_por_tempo(horas, quantidade=qtd)
            custo += recurso.custo_por_uso(self.usos_por_lote * qtd)

        if incluir_dependencias:
            for dep in self.dependencias:
                custo += dep.custo_total(True, _visitados)

        return custo

    def __str__(self):
        part_rec = ", ".join([f"{r.get_nome()} x {q}" for r, q in self.recursos])
        part_dep = ", ".join([d.get_nome() for d in self.dependencias])
        return (f"Atividade(nome={self.nome}, tempo_min={self.tempo_min}, "
                f"usos_por_lote={self.usos_por_lote}, recursos=[{part_rec}], "
                f"deps=[{part_dep}])")
