#!/usr/bin/env python3
"""
Modelo SIR com controles interativos para ajustar parâmetros em tempo real
Modificado para:
 - mostrar probabilidade em tempo real de um suscetível ficar infectado
 - mostrar probabilidade em tempo real de um infectado recuperar-se
 - exibir tempo decorrido em HH:MM:SS
"""

import vpython as vp
import random
import math

class ModeloSIRInterativo:
    def __init__(self):
        # Configurar cena
        self.scene = vp.canvas(title="Modelo SIR Interativo", 
                              width=1000, height=700,
                              background=vp.color.black)
        
        # Parâmetros ajustáveis
        self.num_pessoas = 150
        self.beta = 0.02  # Taxa de transmissão (por unidade de tempo)
        self.gamma = 0.005  # Taxa de recuperação (por unidade de tempo)
        self.raio_infeccao = 1.8
        self.velocidade_max = 0.08
        
        # Estado da simulação
        self.pessoas = []
        self.tempo_seg = 0.0       # tempo decorrido em segundos (float)
        self.passo_count = 0       # número de frames/steps
        self.pausado = False
        self.resetar_necessario = False
        
        # dt por frame (coerente com vp.rate(20))
        self.fps = 20.0
        self.dt = 1.0 / self.fps
        
        # Criar interface
        self.criar_interface()
        self.criar_graficos()
        self.inicializar_simulacao()
    
    def criar_interface(self):
        """Cria controles interativos"""
        self.scene.append_to_caption('\n\n')
        
        # Controles de parâmetros
        self.scene.append_to_caption('<h3>Controles da Simulação</h3>')
        
        # Taxa de transmissão
        self.scene.append_to_caption('Taxa de Transmissão (β): ')
        self.slider_beta = vp.slider(
            min=0.001, max=0.1, value=self.beta, length=200,
            bind=self.ajustar_beta
        )
        self.label_beta = vp.wtext(text=f' {self.beta:.3f}')
        self.scene.append_to_caption('<br>')
        
        # Taxa de recuperação
        self.scene.append_to_caption('Taxa de Recuperação (γ): ')
        self.slider_gamma = vp.slider(
            min=0.001, max=0.02, value=self.gamma, length=200,
            bind=self.ajustar_gamma
        )
        self.label_gamma = vp.wtext(text=f' {self.gamma:.3f}')
        self.scene.append_to_caption('<br>')
        
        # Raio de infecção
        self.scene.append_to_caption('Raio de Infecção: ')
        self.slider_raio = vp.slider(
            min=0.5, max=4.0, value=self.raio_infeccao, length=200,
            bind=self.ajustar_raio
        )
        self.label_raio = vp.wtext(text=f' {self.raio_infeccao:.1f}')
        self.scene.append_to_caption('<br><br>')
        
        # Botões
        self.btn_pausar = vp.button(text='Pausar', bind=self.pausar_resumir)
        self.btn_resetar = vp.button(text='Resetar', bind=self.resetar_simulacao)
        self.scene.append_to_caption('<br><br>')
        
        # Informações em tempo real
        self.info_tempo = vp.wtext(text='Tempo: 00:00:00')
        self.scene.append_to_caption('<br>')
        self.info_populacao = vp.wtext(text='S: 0, I: 0, R: 0')
        self.scene.append_to_caption('<br>')
        self.info_r0 = vp.wtext(text='R₀: 0.00')
        self.scene.append_to_caption('<br>')
        # Novas linhas: probabilidades
        self.info_p_infeccao = vp.wtext(text='P(susc → inf | próximo passo): 0.00%')
        self.scene.append_to_caption('<br>')
        self.info_p_recuperacao = vp.wtext(text='P(inf → rec | próximo passo): 0.00%')
        self.scene.append_to_caption('<br><br>')
        
        # Legenda
        self.scene.append_to_caption('<h4>Legenda:</h4>')
        self.scene.append_to_caption('<span style="color: blue;">🔵 Suscetíveis</span> | ')
        self.scene.append_to_caption('<span style="color: red;">🔴 Infectados</span> | ')
        self.scene.append_to_caption('<span style="color: green;">🟢 Recuperados</span>')
    
    def criar_graficos(self):
        """Cria gráficos em tempo real"""
        self.grafico = vp.graph(
            title='Evolução da Epidemia (Modelo SIR)',
            xtitle='Tempo (s)', ytitle='Número de Pessoas',
            width=500, height=300
        )
        
        self.curva_S = vp.gcurve(graph=self.grafico, color=vp.color.blue, label='Suscetíveis')
        self.curva_I = vp.gcurve(graph=self.grafico, color=vp.color.red, label='Infectados')
        self.curva_R = vp.gcurve(graph=self.grafico, color=vp.color.green, label='Recuperados')
    
    def inicializar_simulacao(self):
        """Inicializa uma nova simulação"""
        # Limpar pessoas existentes
        for pessoa in self.pessoas:
            pessoa['esfera'].visible = False
            del pessoa['esfera']
        self.pessoas = []
        
        # Criar nova população
        for i in range(self.num_pessoas):
            x = random.uniform(-15, 15)
            y = random.uniform(-10, 10)
            
            pessoa = {
                'esfera': vp.sphere(
                    pos=vp.vector(x, y, 0),
                    radius=0.25,
                    color=vp.color.blue
                ),
                'velocidade': vp.vector(
                    random.uniform(-self.velocidade_max, self.velocidade_max),
                    random.uniform(-self.velocidade_max, self.velocidade_max),
                    0
                ),
                'estado': 'S',
                'tempo_infeccao': 0.0
            }
            self.pessoas.append(pessoa)
        
        # Infectar pessoas iniciais (5)
        infectados_iniciais = min(5, len(self.pessoas))
        for i in range(infectados_iniciais):
            self.pessoas[i]['estado'] = 'I'
            self.pessoas[i]['esfera'].color = vp.color.red
        
        # Resetar tempo e gráficos
        self.tempo_seg = 0.0
        self.passo_count = 0
        self.grafico.delete()
        self.criar_graficos()
        
        self.resetar_necessario = False
    
    def ajustar_beta(self, slider):
        """Callback para ajustar taxa de transmissão"""
        self.beta = slider.value
        self.label_beta.text = f' {self.beta:.3f}'
        self.atualizar_r0()
    
    def ajustar_gamma(self, slider):
        """Callback para ajustar taxa de recuperação"""
        self.gamma = slider.value
        self.label_gamma.text = f' {self.gamma:.3f}'
        self.atualizar_r0()
    
    def ajustar_raio(self, slider):
        """Callback para ajustar raio de infecção"""
        self.raio_infeccao = slider.value
        self.label_raio.text = f' {self.raio_infeccao:.1f}'
        self.atualizar_r0()
    
    def atualizar_r0(self):
        """Atualiza o número reprodutivo básico R₀"""
        if self.gamma > 0:
            r0 = self.beta / self.gamma
            self.info_r0.text = f'R₀: {r0:.2f}'
    
    def pausar_resumir(self, btn):
        """Pausa ou resume a simulação"""
        self.pausado = not self.pausado
        btn.text = 'Resumir' if self.pausado else 'Pausar'
    
    def resetar_simulacao(self, btn):
        """Marca para resetar a simulação"""
        self.resetar_necessario = True
    
    def _formatar_tempo_hhmmss(self, seconds: float) -> str:
        """Formata segundos float em HH:MM:SS (inteiro)"""
        total = int(seconds)
        hh = total // 3600
        mm = (total % 3600) // 60
        ss = total % 60
        return f'{hh:02d}:{mm:02d}:{ss:02d}'
    
    def atualizar_info(self):
        """Atualiza informações em tempo real e calcula probabilidades"""
        S = sum(1 for p in self.pessoas if p['estado'] == 'S')
        I = sum(1 for p in self.pessoas if p['estado'] == 'I')
        R = sum(1 for p in self.pessoas if p['estado'] == 'R')
        
        # Atualiza tempo formatado
        self.info_tempo.text = f'Tempo: {self._formatar_tempo_hhmmss(self.tempo_seg)}'
        self.info_populacao.text = f'Suscetíveis: {S}, Infectados: {I}, Recuperados: {R}'
        
        # Probabilidade por passo (Δt = self.dt)
        # Probabilidade de transmissão por par (infectado-suscetível) no intervalo dt:
        p_pair = 1.0 - math.exp(-self.beta * self.dt)
        # Probabilidade de recuperação por infectado no intervalo dt:
        p_rec_frame = 1.0 - math.exp(-self.gamma * self.dt)
        
        # Para cada suscetível, calcule n = infectados dentro do raio e p_susc = 1 - (1 - p_pair)^n
        probs_susc = []
        if S > 0:
            infectados = [p for p in self.pessoas if p['estado'] == 'I']
            for susc in (p for p in self.pessoas if p['estado'] == 'S'):
                n = 0
                susc_pos = susc['esfera'].pos
                for inf in infectados:
                    if vp.mag(inf['esfera'].pos - susc_pos) < self.raio_infeccao:
                        n += 1
                if n == 0:
                    probs_susc.append(0.0)
                else:
                    # prob que esse susc seja infectado neste passo
                    p_susc = 1.0 - ((1.0 - p_pair) ** n)
                    probs_susc.append(p_susc)
            # média dentre todos os suscetíveis
            avg_p_susc = sum(probs_susc) / len(probs_susc) if probs_susc else 0.0
        else:
            avg_p_susc = 0.0
        
        # Atualiza textos (como porcentagem)
        self.info_p_infeccao.text = f'Probabilidade de suscetíveis para infectados: {avg_p_susc * 100:.2f}%'
        self.info_p_recuperacao.text = f'Probabilidade de infectados para recuperados: {p_rec_frame * 100:.2f}%'
        
        return S, I, R
    
    def executar_passo(self):
        """Executa um passo da simulação"""
        if self.pausado:
            return
        
        # Mover pessoas (mantive movimento por passo para compatibilidade)
        for pessoa in self.pessoas:
            pessoa['esfera'].pos += pessoa['velocidade']
            
            # Rebater nas bordas
            if abs(pessoa['esfera'].pos.x) > 15:
                pessoa['velocidade'].x *= -1
            if abs(pessoa['esfera'].pos.y) > 10:
                pessoa['velocidade'].y *= -1
        
        # Probabilidades por passo (dt)
        p_pair = 1.0 - math.exp(-self.beta * self.dt)     # por par inf-susc por passo
        p_rec_frame = 1.0 - math.exp(-self.gamma * self.dt)  # por infectado por passo
        
        # Verificar infecções (usando probabilidade por par)
        infectados = [p for p in self.pessoas if p['estado'] == 'I']
        suscetiveis = [p for p in self.pessoas if p['estado'] == 'S']
        
        # Para evitar que um suscetível mude de estado e ainda infecte outros no mesmo passo,
        # recolhemos quem vai ser infectado primeiro e atualizamos após.
        a_infectar = []
        for infectado in infectados:
            for suscetivel in suscetiveis:
                dist = vp.mag(infectado['esfera'].pos - suscetivel['esfera'].pos)
                if dist < self.raio_infeccao:
                    if random.random() < p_pair:
                        a_infectar.append(suscetivel)
        
        # aplicar infecções (sem duplicatas) - versão robusta usando id()
        seen = set()
        for s in a_infectar:
            sid = id(s)
            if sid in seen:
                continue
            seen.add(sid)
            if s['estado'] == 'S':
                s['estado'] = 'I'
                s['esfera'].color = vp.color.red
                s['tempo_infeccao'] = 0.0
        
        # Verificar recuperações (estocástico por passo)
        for pessoa in self.pessoas:
            if pessoa['estado'] == 'I':
                # incremento de tempo de infecção (apenas informativo)
                pessoa['tempo_infeccao'] += self.dt
                # probabilidade de recuperar neste passo:
                if random.random() < p_rec_frame:
                    pessoa['estado'] = 'R'
                    pessoa['esfera'].color = vp.color.green
        
        # Atualizar contadores de tempo
        self.tempo_seg += self.dt
        self.passo_count += 1
    
    def atualizar_graficos(self):
        """Atualiza gráficos a cada 5 passos"""
        if self.passo_count % 5 == 0:
            S, I, R = self.atualizar_info()
            # usar tempo em segundos como eixo x
            self.curva_S.plot(self.tempo_seg, S)
            self.curva_I.plot(self.tempo_seg, I)
            self.curva_R.plot(self.tempo_seg, R)
    
    def executar(self):
        """Loop principal da simulação"""
        print("Simulação SIR Interativa iniciada!")
        print("Use os controles na interface web para ajustar parâmetros")
        print("Pressione Ctrl+C no terminal para sair")
        
        self.atualizar_r0()
        
        try:
            while True:
                vp.rate(int(self.fps))  # FPS configurável (padronizado a 20)
                
                if self.resetar_necessario:
                    self.inicializar_simulacao()
                
                self.executar_passo()
                self.atualizar_graficos()
                
        except KeyboardInterrupt:
            print("Simulação encerrada pelo usuário")

def main():
    simulacao = ModeloSIRInterativo()
    simulacao.executar()

if __name__ == "__main__":
    main()
