# -*- coding: utf-8 -*-
from odoo import models, fields, api

class BpmInstance(models.Model):
    _name = 'bpm.instance'
    _description = 'Instance de Processus BPM'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string="Référence", required=True, copy=False, readonly=True, default='New')
    process_id = fields.Many2one('bpm.process', string="Processus", required=True)
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('running', 'En cours'),
        ('done', 'Terminé')
    ], default='draft', string="État")
    
    # Liens vers les documents cibles (Vente, Inventaire, Facture)
    res_model = fields.Char(string="Modèle Cible")
    res_id = fields.Integer(string="ID Enregistrement")
    res_name = fields.Char(string="Nom de l'enregistrement", compute='_compute_res_name')

    @api.depends('res_model', 'res_id')
    def _compute_res_name(self):
        for record in self:
            if record.res_model and record.res_id:
                target = self.env[record.res_model].browse(record.res_id)
                record.res_name = target.display_name
            else:
                record.res_name = "Aucun"

    # --- C'est ici que se passe la magie des Notifications ---
    def action_next_step(self):
        """ Passe à l'étape suivante et notifie le responsable """
        for instance in self:
            # 1. Logique de changement d'étape (à compléter selon ton graphe)
            # instance.current_node_id = instance.next_node_id ...
            
            # 2. ENVOI DE LA NOTIFICATION (Mission Kodjo)
            instance._send_notification_email()

    def _send_notification_email(self):
        """ Envoie le mail avec le lien direct """
        self.ensure_one()
        # On cherche le template qu'on va créer juste après
        template = self.env.ref('custom_bpm.email_template_bpm_notification', raise_if_not_found=False)
        
        if template:
            template.send_mail(self.id, force_send=True)
            
        # On ajoute aussi une note dans le chat interne
        self.message_post(body="Notification envoyée au responsable pour validation.")