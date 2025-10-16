from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.models import db, Notificacao, User

notificacoes_bp = Blueprint('notificacoes', __name__)


@notificacoes_bp.route('/notificacoes', methods=['GET'])
@jwt_required()
def get_notificacoes():
    """Lista notificações do usuário autenticado"""
    try:
        user_id = get_jwt_identity()
        
        notificacoes = Notificacao.query.filter_by(
            user_id=user_id
        ).order_by(Notificacao.data.desc()).all()
        
        return jsonify([notif.to_dict() for notif in notificacoes]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@notificacoes_bp.route('/notificacoes/nao-lidas', methods=['GET'])
@jwt_required()
def get_notificacoes_nao_lidas():
    """Lista notificações não lidas do usuário"""
    try:
        user_id = get_jwt_identity()
        
        notificacoes = Notificacao.query.filter_by(
            user_id=user_id,
            lida=False
        ).order_by(Notificacao.data.desc()).all()
        
        return jsonify({
            'count': len(notificacoes),
            'notificacoes': [notif.to_dict() for notif in notificacoes]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@notificacoes_bp.route('/notificacoes/<int:notificacao_id>/marcar-lida', methods=['PUT'])
@jwt_required()
def marcar_como_lida(notificacao_id):
    """Marca notificação como lida"""
    try:
        user_id = get_jwt_identity()
        
        notificacao = Notificacao.query.filter_by(
            id=notificacao_id,
            user_id=user_id
        ).first()
        
        if not notificacao:
            return jsonify({'error': 'Notificação não encontrada'}), 404
        
        notificacao.lida = True
        db.session.commit()
        
        return jsonify({
            'message': 'Notificação marcada como lida',
            'notificacao': notificacao.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@notificacoes_bp.route('/notificacoes/marcar-todas-lidas', methods=['PUT'])
@jwt_required()
def marcar_todas_lidas():
    """Marca todas as notificações do usuário como lidas"""
    try:
        user_id = get_jwt_identity()
        
        notificacoes = Notificacao.query.filter_by(
            user_id=user_id,
            lida=False
        ).all()
        
        for notificacao in notificacoes:
            notificacao.lida = True
        
        db.session.commit()
        
        return jsonify({
            'message': f'{len(notificacoes)} notificações marcadas como lidas'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@notificacoes_bp.route('/notificacoes', methods=['POST'])
@jwt_required()
def criar_notificacao():
    """Cria notificação manual (apenas admin)"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_admin:
            return jsonify({'error': 'Acesso negado'}), 403
        
        data = request.get_json()
        
        notificacao = Notificacao(
            user_id=data['user_id'],
            robo_id=data.get('robo_id'),
            titulo=data['titulo'],
            mensagem=data['mensagem']
        )
        
        db.session.add(notificacao)
        db.session.commit()
        
        return jsonify({
            'message': 'Notificação criada com sucesso',
            'notificacao': notificacao.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

