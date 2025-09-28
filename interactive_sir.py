#!/usr/bin/env python3
"""
Modelo SIR com controles interativos para ajustar parâmetros em tempo real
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
        self.beta = 0.02  # Taxa de transmissão
        self.gamma = 0.005  # Taxa de recuperação
        self.raio_infeccao = 1.8
        self.velocidade_max = 0.08
        
        # Estado da simulação
        self.pessoas = []
        self.tempo = 0
        self.pausado = False
        self.resetar_necessario = False
        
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
        self.info_tempo = vp.wtext(text='Tempo: 0')
        self.scene.append_to_caption('<br>')
        self.info_populacao = vp.wtext(text='S: 0, I: 0, R: 0')
        self.scene.append_to_caption('<br>')
        self.info_r0 = vp.wtext(text='R₀: 0.00')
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
            xtitle='Tempo', ytitle='Número de Pessoas',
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
                'tempo_infeccao': 0
            }
            self.pessoas.append(pessoa)
        
        # Infectar pessoas iniciais (5)
        infectados_iniciais = min(5, len(self.pessoas))
        for i in range(infectados_iniciais):
            self.pessoas[i]['estado'] = 'I'
            self.pessoas[i]['esfera'].color = vp.color.red
        
        # Resetar tempo e gráficos
        self.tempo = 0
        self.grafico.delete()
        self.curva_S = vp.gcurve(graph=self.grafico, color=vp.color.blue, label='Suscetíveis')
        self.curva_I = vp.gcurve(graph=self.grafico, color=vp.color.red, label='Infectados')
        self.curva_R = vp.gcurve(graph=self.grafico, color=vp.color.green, label='Recuperados')
        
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
    
    def atualizar_info(self):
        """Atualiza informações em tempo real"""
        S = sum(1 for p in self.pessoas if p['estado'] == 'S')
        I = sum(1 for p in self.pessoas if p['estado'] == 'I')
        R = sum(1 for p in self.pessoas if p['estado'] == 'R')
        
        self.info_tempo.text = f'Tempo: {self.tempo}'
        self.info_populacao.text = f'S: {S}, I: {I}, R: {R}'
        
        return S, I, R
    
    def executar_passo(self):
        """Executa um passo da simulação"""
        if self.pausado:
            return
        
        # Mover pessoas
        for pessoa in self.pessoas:
            pessoa['esfera'].pos += pessoa['velocidade']
            
            # Rebater nas bordas
            if abs(pessoa['esfera'].pos.x) > 15:
                pessoa['velocidade'].x *= -1
            if abs(pessoa['esfera'].pos.y) > 10:
                pessoa['velocidade'].y *= -1
        
        # Verificar infecções
        infectados = [p for p in self.pessoas if p['estado'] == 'I']
        suscetiveis = [p for p in self.pessoas if p['estado'] == 'S']
        
        for infectado in infectados:
            for suscetivel in suscetiveis:
                dist = vp.mag(infectado['esfera'].pos - suscetivel['esfera'].pos)
                if dist < self.raio_infeccao:
                    if random.random() < (self.beta / 20):  # Por frame
                        suscetivel['estado'] = 'I'
                        suscetivel['esfera'].color = vp.color.red
                        suscetivel['tempo_infeccao'] = 0
        
        # Verificar recuperações
        tempo_recuperacao = int(1 / max(self.gamma, 0.001))
        for pessoa in self.pessoas:
            if pessoa['estado'] == 'I':
                pessoa['tempo_infeccao'] += 1
                if pessoa['tempo_infeccao'] >= tempo_recuperacao:
                    pessoa['estado'] = 'R'
                    pessoa['esfera'].color = vp.color.green
        
        self.tempo += 1
    
    def atualizar_graficos(self):
        """Atualiza gráficos a cada 5 passos"""
        if self.tempo % 5 == 0:
            S, I, R = self.atualizar_info()
            self.curva_S.plot(self.tempo // 5, S)
            self.curva_I.plot(self.tempo // 5, I)
            self.curva_R.plot(self.tempo // 5, R)
    
    def executar(self):
        """Loop principal da simulação"""
        print("Simulação SIR Interativa iniciada!")
        print("Use os controles na interface web para ajustar parâmetros")
        print("Pressione Ctrl+C no terminal para sair")
        
        self.atualizar_r0()
        
        try:
            while True:
                vp.rate(20)  # 20 FPS
                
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