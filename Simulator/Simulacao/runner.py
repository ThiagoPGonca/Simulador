"""
Runner da simulação com SimPy.

Depende das classes de domínio em Insumo/:
- Insumo/Recursos.py: RecursoBase / RecursoHumano / RecursoFisico
- Insumo/Atividade.py: Atividade (get_tempo_min, get_recursos, get_dependencias, get_nome)
- Insumo/Rotina.py: Rotina (get_atividades)

Métricas coletadas:
- makespan (minutos)
- utilização média por recurso (0..1)
- tempo de espera por atividade (queue/wait time)
"""
import simpy
from Insumos.Atividade import Atividade
from Insumos.Rotina import Rotina
from Insumos.Recursos import RecursoFisico, RecursoHumano, RecursoBase

class SimResourceWrapper:
    """
    Envolve um recurso lógico com um simpy.Resource e acumula utilização.
    Utilização = (integral de unidades-ocupadas) / (capacidade * tempo_total)
    """
    def __init__(self, env, recurso_base):
        self.env = env
        self.recurso_base = recurso_base

        cap = int(self.recurso_base.capacidade())
        if cap <= 0:
            raise ValueError(
                f"Capacidade inválida para o recurso '{self.recurso_base.get_nome()}': {cap}"
            )
        self.capacity = cap
        self.resource = simpy.Resource(env, capacity=self.capacity)

        # Métrica contínua: integral de unidades ocupadas ao longo do tempo
        self._occupied_units = 0
        self._last_change = env.now
        self._busy_time_integral = 0.0

    def _accumulate_busy_time(self):
        now = self.env.now
        delta = now - self._last_change
        if delta > 0:
            self._busy_time_integral += delta * self._occupied_units
            self._last_change = now

    def mark_acquired(self, units=1):
        # Chame imediatamente após adquirir 'units' unidades
        self._accumulate_busy_time()
        self._occupied_units += int(units)

    def mark_released(self, units=1):
        # Chame imediatamente antes/depois de liberar 'units' unidades
        self._accumulate_busy_time()
        self._occupied_units -= int(units)
        if self._occupied_units < 0:
            self._occupied_units = 0  # proteção

    def finalize(self):
        # Fecha a integral até o instante atual
        self._accumulate_busy_time()

    def utilization(self, total_time):
        total_time = float(total_time)
        if total_time <= 0 or self.capacity <= 0:
            return 0.0
        return self._busy_time_integral / (self.capacity * total_time)


class SimRunner:
    """
    Executa uma Rotina (workflow) no SimPy.

    Como funciona:
    - Cada Atividade vira um processo:
        1) espera dependências terminarem,
        2) solicita as unidades de recurso necessárias,
        3) executa por get_tempo_min(),
        4) libera recursos e sinaliza término.

    Métricas:
    - makespan: tempo total até a última atividade terminar (min)
    - utilization por recurso: {nome_recurso: 0..1}
    - wait_time por atividade: {nome_atividade: minutos aguardando recursos}
    """
    def __init__(self, rotina):
        self.rotina = rotina
        self.env = simpy.Environment()
        self.resource_map = {}   # {recurso_logico: SimResourceWrapper}
        self.done_events = {}    # {atividade: Event}
        self.makespan = 0.0

        # métricas por atividade
        self._activity_metrics = {}  # nome -> dict com tempos (wait, start, finish, service)

    # ---------- preparação ----------
    def _ensure_resources(self):
        for at in self.rotina.get_atividades():
            for recurso, _ in at.get_recursos():
                if recurso not in self.resource_map:
                    self.resource_map[recurso] = SimResourceWrapper(self.env, recurso)

    def _ensure_done_events(self):
        for at in self.rotina.get_atividades():
            self.done_events[at] = self.env.event()

    # ---------- processo de atividade ----------
    def _atividade_proc(self, atv):
        nome = atv.get_nome()
        self._activity_metrics[nome] = {
            "ready": self.env.now,   # ficou pronta para tentar iniciar
            "wait": 0.0,
            "start": None,
            "finish": None,
            "service": float(atv.get_tempo_min()),
        }

        # (1) Esperar dependências
        deps = atv.get_dependencias()
        if deps:
            yield self.env.all_of([self.done_events[d] for d in deps])

        # (2) Solicitar todos os recursos necessários
        reqs = []
        qty_per_wrapper = {}
        request_start = self.env.now  # começo da tentativa de reservar recursos

        for recurso, qtd in atv.get_recursos():
            wrap = self.resource_map[recurso]
            qtd = int(qtd)
            qty_per_wrapper[wrap] = qty_per_wrapper.get(wrap, 0) + qtd
            for _ in range(qtd):
                req = wrap.resource.request()
                reqs.append((wrap, req))

        if reqs:
            # Espera até todos os reqs estarem concedidos
            yield self.env.all_of([r for (_, r) in reqs])

        # (métrica) tempo de espera até de fato iniciar
        self._activity_metrics[nome]["start"] = self.env.now
        self._activity_metrics[nome]["wait"] = self.env.now - request_start

        # (3) Marcar aquisição para métricas de utilização
        for wrap, units in qty_per_wrapper.items():
            wrap.mark_acquired(units)

        # Executar (tempo = get_tempo_min)
        dur = float(atv.get_tempo_min())
        if dur > 0:
            yield self.env.timeout(dur)

        # (4) Liberar recursos e atualizar métricas
        for wrap, units in qty_per_wrapper.items():
            wrap.mark_released(units)
        for wrap, req in reqs:
            wrap.resource.release(req)

        self._activity_metrics[nome]["finish"] = self.env.now

        # Sinalizar término
        self.done_events[atv].succeed()

    # ---------- execução ----------
    def run(self, until=None):
        self._ensure_resources()
        self._ensure_done_events()

        # Lançar um processo por atividade
        for at in self.rotina.get_atividades():
            print(at.get_nome() + " iniciado")
            self.env.process(self._atividade_proc(at))

        if until is None:
            # Rodar até todas concluírem
            def all_done():
                return all(ev.triggered for ev in self.done_events.values())
            while not all_done():
                self.env.step()
            self.makespan = self.env.now
        else:
            self.env.run(until=until)
            self.makespan = self.env.now

        # Finalizar métricas de recursos
        for wrap in self.resource_map.values():
            wrap.finalize()

        return self.makespan

    # ---------- relatórios ----------
    def report_utilization(self):
        total = self.makespan
        return {
            rec.get_nome(): wrap.utilization(total)
            for rec, wrap in self.resource_map.items()
        }

    def report_activity_waits(self):
        # retorna {atividade: wait_time_min}
        return {name: m["wait"] for name, m in self._activity_metrics.items()}

    def report_activity_times(self):
        # retorna {atividade: {ready, start, finish, service}}
        return self._activity_metrics.copy()
