import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Download, LogOut, Bell, Video, Package, CheckCircle } from 'lucide-react'
import Notificacoes from './Notificacoes'

export default function Dashboard({ user, token, onLogout }) {
  const [robos, setRobos] = useState([])
  const [notificacoes, setNotificacoes] = useState([])
  const [countNaoLidas, setCountNaoLidas] = useState(0)
  const [loading, setLoading] = useState(true)
  const [showNotificacoes, setShowNotificacoes] = useState(false)

  useEffect(() => {
    carregarDados()
  }, [])

  const carregarDados = async () => {
    try {
      // Carregar robôs contratados
      const resRobos = await fetch('/api/robos/meus', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })
      const dataRobos = await resRobos.json()
      setRobos(dataRobos)

      // Carregar notificações não lidas
      const resNotif = await fetch('/api/notificacoes/nao-lidas', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })
      const dataNotif = await resNotif.json()
      setCountNaoLidas(dataNotif.count)
      
    } catch (error) {
      console.error('Erro ao carregar dados:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = async (roboId, roboNome) => {
    try {
      const response = await fetch(`/api/robos/${roboId}/download`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (!response.ok) {
        const error = await response.json()
        alert(error.error || 'Erro ao fazer download')
        return
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = roboNome
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)

      // Atualizar dados após download
      carregarDados()
    } catch (error) {
      console.error('Erro ao baixar robô:', error)
      alert('Erro ao fazer download do arquivo')
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Carregando...</p>
        </div>
      </div>
    )
  }

  if (showNotificacoes) {
    return (
      <Notificacoes
        token={token}
        onVoltar={() => {
          setShowNotificacoes(false)
          carregarDados()
        }}
      />
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Painel de Assinantes</h1>
              <p className="text-sm text-gray-600">Bem-vindo, {user.nome}</p>
            </div>
            <div className="flex gap-3">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setShowNotificacoes(true)}
                className="relative"
              >
                <Bell className="h-4 w-4 mr-2" />
                Notificações
                {countNaoLidas > 0 && (
                  <Badge className="ml-2 bg-red-500 text-white px-2 py-0.5 text-xs">
                    {countNaoLidas}
                  </Badge>
                )}
              </Button>
              <Button variant="outline" size="sm" onClick={onLogout}>
                <LogOut className="h-4 w-4 mr-2" />
                Sair
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Meus Robôs</h2>
          <p className="text-gray-600">Gerencie seus robôs contratados, faça downloads e assista aos vídeos de instalação</p>
        </div>

        {robos.length === 0 ? (
          <Card className="text-center py-12">
            <CardContent>
              <Package className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Nenhum robô contratado
              </h3>
              <p className="text-gray-600">
                Você ainda não possui robôs contratados. Entre em contato com o suporte para adicionar assinaturas.
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {robos.map((assinatura) => {
              const robo = assinatura.robo
              const atualizacaoDisponivel = assinatura.ultima_versao_baixada !== robo.versao
              
              return (
                <Card key={assinatura.id} className="hover:shadow-lg transition-shadow">
                  <CardHeader>
                    <div className="flex justify-between items-start">
                      <div>
                        <CardTitle className="text-lg">{robo.nome}</CardTitle>
                        <CardDescription className="mt-1">
                          Versão {robo.versao}
                        </CardDescription>
                      </div>
                      {atualizacaoDisponivel && (
                        <Badge className="bg-green-500 text-white">
                          Nova versão
                        </Badge>
                      )}
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <p className="text-sm text-gray-600 line-clamp-2">
                      {robo.descricao || 'Robô de trading automatizado'}
                    </p>
                    
                    <div className="flex flex-col gap-2">
                      <Button
                        onClick={() => handleDownload(robo.id, robo.arquivo_nome)}
                        className="w-full"
                      >
                        <Download className="h-4 w-4 mr-2" />
                        Baixar Robô
                      </Button>
                      
                      {robo.video_url && (
                        <Button
                          variant="outline"
                          onClick={() => window.open(robo.video_url, '_blank')}
                          className="w-full"
                        >
                          <Video className="h-4 w-4 mr-2" />
                          Vídeo de Instalação
                        </Button>
                      )}
                    </div>

                    <div className="pt-2 border-t text-xs text-gray-500">
                      <div className="flex items-center gap-1">
                        {assinatura.ultima_versao_baixada ? (
                          <>
                            <CheckCircle className="h-3 w-3 text-green-600" />
                            Última versão baixada: {assinatura.ultima_versao_baixada}
                          </>
                        ) : (
                          <>
                            <Download className="h-3 w-3" />
                            Ainda não baixado
                          </>
                        )}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )
            })}
          </div>
        )}
      </main>
    </div>
  )
}

