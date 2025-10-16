from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from src.models.models import db, Robo, Assinatura, User, Notificacao
import os
from datetime import datetime

robos_bp = Blueprint('robos', __name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads', 'robos')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'ex4', 'ex5', 'zip', 'rar', 'mq4', 'mq5'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@robos_bp.route('/robos', methods=['GET'])
@jwt_required()
def get_robos():
    """Lista todos os robôs ativos"""
    try:
        robos = Robo.query.filter_by(ativo=True).all()
        return jsonify([robo.to_dict() for robo in robos]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@robos_bp.route('/robos/meus', methods=['GET'])
@jwt_required()
def get_meus_robos():
    """Lista robôs contratados pelo usuário autenticado"""
    try:
        user_id = get_jwt_identity()
        
        assinaturas = Assinatura.query.filter_by(
            user_id=user_id,
            ativo=True
        ).all()
        
        return jsonify([assinatura.to_dict() for assinatura in assinaturas]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@robos_bp.route('/robos/<int:robo_id>/download', methods=['GET'])
@jwt_required()
def download_robo(robo_id):
    """Faz download do arquivo do robô (apenas se usuário tiver assinatura ativa)"""
    try:
        user_id = get_jwt_identity()
        
        # Verifica se usuário tem assinatura ativa deste robô
        assinatura = Assinatura.query.filter_by(
            user_id=user_id,
            robo_id=robo_id,
            ativo=True
        ).first()
        
        if not assinatura:
            return jsonify({'error': 'Você não tem acesso a este robô'}), 403
        
        # Busca o robô
        robo = Robo.query.get(robo_id)
        if not robo:
            return jsonify({'error': 'Robô não encontrado'}), 404
        
        # Atualiza última versão baixada
        assinatura.ultima_versao_baixada = robo.versao
        db.session.commit()
        
        # Retorna arquivo
        file_path = robo.arquivo_path
        if not os.path.exists(file_path):
            return jsonify({'error': 'Arquivo não encontrado no servidor'}), 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=robo.arquivo_nome
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@robos_bp.route('/robos', methods=['POST'])
@jwt_required()
def criar_robo():
    """Cria novo robô (apenas admin)"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_admin:
            return jsonify({'error': 'Acesso negado'}), 403
        
        # Verifica se há arquivo
        if 'arquivo' not in request.files:
            return jsonify({'error': 'Arquivo não enviado'}), 400
        
        file = request.files['arquivo']
        
        if file.filename == '':
            return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Tipo de arquivo não permitido'}), 400
        
        # Salva arquivo
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        file.save(file_path)
        
        # Cria robô no banco
        robo = Robo(
            nome=request.form.get('nome'),
            descricao=request.form.get('descricao'),
            versao=request.form.get('versao'),
            arquivo_nome=filename,
            arquivo_path=file_path,
            video_url=request.form.get('video_url')
        )
        
        db.session.add(robo)
        db.session.commit()
        
        return jsonify({
            'message': 'Robô criado com sucesso',
            'robo': robo.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@robos_bp.route('/robos/<int:robo_id>', methods=['PUT'])
@jwt_required()
def atualizar_robo(robo_id):
    """Atualiza robô e notifica usuários (apenas admin)"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_admin:
            return jsonify({'error': 'Acesso negado'}), 403
        
        robo = Robo.query.get(robo_id)
        if not robo:
            return jsonify({'error': 'Robô não encontrado'}), 404
        
        versao_anterior = robo.versao
        
        # Atualiza arquivo se enviado
        if 'arquivo' in request.files:
            file = request.files['arquivo']
            if file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                unique_filename = f"{timestamp}_{filename}"
                file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
                file.save(file_path)
                
                robo.arquivo_nome = filename
                robo.arquivo_path = file_path
        
        # Atualiza campos
        if request.form.get('nome'):
            robo.nome = request.form.get('nome')
        if request.form.get('descricao'):
            robo.descricao = request.form.get('descricao')
        if request.form.get('versao'):
            robo.versao = request.form.get('versao')
        if request.form.get('video_url'):
            robo.video_url = request.form.get('video_url')
        
        robo.data_atualizacao = datetime.utcnow()
        db.session.commit()
        
        # Se versão mudou, notifica todos os assinantes
        if request.form.get('versao') and request.form.get('versao') != versao_anterior:
            assinaturas = Assinatura.query.filter_by(robo_id=robo_id, ativo=True).all()
            
            for assinatura in assinaturas:
                notificacao = Notificacao(
                    user_id=assinatura.user_id,
                    robo_id=robo_id,
                    titulo=f'Nova versão disponível: {robo.nome}',
                    mensagem=f'O robô {robo.nome} foi atualizado para a versão {robo.versao}. Faça o download da nova versão!'
                )
                db.session.add(notificacao)
            
            db.session.commit()
        
        return jsonify({
            'message': 'Robô atualizado com sucesso',
            'robo': robo.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@robos_bp.route('/assinaturas', methods=['POST'])
@jwt_required()
def criar_assinatura():
    """Cria assinatura de robô para usuário (apenas admin)"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_admin:
            return jsonify({'error': 'Acesso negado'}), 403
        
        data = request.get_json()
        
        # Verifica se já existe assinatura ativa
        assinatura_existente = Assinatura.query.filter_by(
            user_id=data['user_id'],
            robo_id=data['robo_id'],
            ativo=True
        ).first()
        
        if assinatura_existente:
            return jsonify({'error': 'Assinatura já existe'}), 400
        
        assinatura = Assinatura(
            user_id=data['user_id'],
            robo_id=data['robo_id']
        )
        
        db.session.add(assinatura)
        db.session.commit()
        
        # Cria notificação de boas-vindas
        robo = Robo.query.get(data['robo_id'])
        notificacao = Notificacao(
            user_id=data['user_id'],
            robo_id=data['robo_id'],
            titulo=f'Bem-vindo ao {robo.nome}!',
            mensagem=f'Sua assinatura do robô {robo.nome} está ativa. Faça o download e assista ao vídeo de instalação.'
        )
        db.session.add(notificacao)
        db.session.commit()
        
        return jsonify({
            'message': 'Assinatura criada com sucesso',
            'assinatura': assinatura.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

