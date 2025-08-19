from odoo import _, api, fields, models

class ServiceTeam(models.Model):
    _name = 'service.team'
    _rec_name = 'team_name'

    team_name = fields.Char("Team Name", required=True)
    team_leader_id = fields.Many2one('res.users', string="Team Leader", required=True)
    team_member_ids = fields.Many2many('res.users', string='Team Members')
    