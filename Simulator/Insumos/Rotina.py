class Rotina:
    """
    Conjunto de atividades que formam uma rotina (workflow).
    """

    def __init__(self, nome):
        self.nome = nome
        self.atividades = []  # [Atividade, ...]

    # --------- Getters / Setters ---------
    def get_nome(self):
        return self.nome

    def set_nome(self, novo_nome):
        self.nome = novo_nome

    def get_atividades(self):
        return list(self.atividades)

    # --------- Operações principais ---------
    def adicionar_atividade(self, atividade):
        if atividade not in self.atividades:
            self.atividades.append(atividade)

    def custo_total(self):
        """
        Soma custos de todas as atividades considerando dependências.
        Dica: para não contar duas vezes, pode-se somar apenas atividades sem dependentes,
        mas aqui vamos somar tudo DESLIGANDO a soma das dependências.
        """
        total = 0.0
        for at in self.atividades:
            total += at.custo_total(incluir_dependencias=False)
        return total

    def __str__(self):
        nomes = ", ".join([a.get_nome() for a in self.atividades])
        return f"Rotina(nome={self.nome}, atividades=[{nomes}])"

