# =========================
# RecursoBase (abstract-ish)
# =========================
class RecursoBase:
    """
    Recurso genérico (base class).
    - nome: identificação do recurso
    - custo_base_hora: custo por hora (hourly rate)
    """

    def __init__(self, nome, custo_base_hora=0.0):
        self.nome = nome
        self.custo_base_hora = float(custo_base_hora)

    # --------- Getters / Setters ---------
    def get_nome(self):
        return self.nome

    def set_nome(self, novo_nome):
        self.nome = novo_nome

    def get_custo_base_hora(self):
        return self.custo_base_hora

    def set_custo_base_hora(self, novo_custo):
        self.custo_base_hora = float(novo_custo)

    # --------- Interface comum ---------
    def capacidade(self):
        """
        Deve retornar a capacidade simultânea (ex.: headcount, nº máquinas).
        Subclasses devem sobrescrever.
        """
        return 1  # padrão simples

    def custo_por_tempo(self, horas, quantidade=1):
        """
        Custo proporcional ao tempo (para humanos e/ou físicos).
        """
        return self.custo_base_hora * float(horas) * int(quantidade)

    def custo_por_uso(self, usos=1):
        """
        Custo por uso/setup (normalmente relevante para recurso físico).
        Subclasses podem sobrescrever; por padrão, zero.
        """
        return 0.0

    def __str__(self):
        return f"{self.__class__.__name__}(nome={self.nome}, custo_base_hora={self.custo_base_hora})"


# =========================
# RecursoHumano (HumanResource)
# =========================
class RecursoHumano(RecursoBase):
    """
    Recurso humano com headcount (quantas pessoas ao mesmo tempo).
    Pode ter lista de habilidades, se desejar, e regras de turno mais tarde.
    """

    def __init__(self, nome, custo_base_hora=0.0, headcount=1, skills=None):
        super().__init__(nome, custo_base_hora)
        self.headcount = int(headcount)
        self.skills = list(skills) if skills is not None else []

    # --------- Getters / Setters ---------
    def get_headcount(self):
        return self.headcount

    def set_headcount(self, novo_headcount):
        self.headcount = int(novo_headcount)

    def get_skills(self):
        return list(self.skills)

    def add_skill(self, skill):
        if skill not in self.skills:
            self.skills.append(skill)

    # --------- Implementação interface ---------
    def capacidade(self):
        return self.headcount

    # custo_por_uso permanece 0 para humanos (em geral)


# =========================
# RecursoFisico (PhysicalResource)
# =========================
class RecursoFisico(RecursoBase):
    """
    Recurso físico com número de unidades (máquinas/estações).
    Suporta custo de setup por lote e custo por ciclo/uso.
    """

    def __init__(self, nome, custo_base_hora=0.0, unidades=1,
                 custo_setup_por_lote=0.0, custo_por_uso_unico=0.0):
        super().__init__(nome, custo_base_hora)
        self.unidades = int(unidades)
        self.custo_setup_por_lote = float(custo_setup_por_lote)
        self.custo_por_uso_unico = float(custo_por_uso_unico)

    # --------- Getters / Setters ---------
    def get_unidades(self):
        return self.unidades

    def set_unidades(self, novo_valor):
        self.unidades = int(novo_valor)

    def get_custo_setup_por_lote(self):
        return self.custo_setup_por_lote

    def set_custo_setup_por_lote(self, novo_valor):
        self.custo_setup_por_lote = float(novo_valor)

    def get_custo_por_uso_unico(self):
        return self.custo_por_uso_unico

    def set_custo_por_uso_unico(self, novo_valor):
        self.custo_por_uso_unico = float(novo_valor)

    # --------- Implementação interface ---------
    def capacidade(self):
        return self.unidades

    def custo_por_uso(self, usos=1):
        usos = int(usos)
        return self.custo_setup_por_lote + self.custo_por_uso_unico * usos
