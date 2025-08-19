from odoo import _, api, fields, models
from odoo.exceptions import UserError, Warning

class SaleOrderInherit(models.Model):
    _inherit = 'sale.order'

    is_booking_order = fields.Boolean("Is Booking Order", default=False, readonly=True)
    booking_start = fields.Datetime("Booking Start", required=True)
    booking_end = fields.Datetime("Booking End", required=True)
    work_order_name = fields.Char(
        string="Work Order",
        compute="_compute_work_order_name"
        )
    
    team_id = fields.Many2one('service.team', string="Team" , required=True)
    team_leader_id = fields.Many2one('res.users', string="Team Leader")
    team_members_ids = fields.Many2many('res.users', string='Team Members')

    @api.onchange('team_id')
    def _onchange_team_id(self):
        if self.team_id:
            self.team_leader_id = self.team_id.team_leader_id.id        
            self.team_members_ids = [(6, 0, self.team_id.team_member_ids.ids)]
        else:
            self.team_leader_id = False
            self.team_members_ids = [(5, 0, 0)]

    def action_check_team(self):
        self.ensure_one()
        if not (self.team_id and self.booking_start and self.booking_end):
            return UserError(_("Please select a team and set booking start and end dates."))
        Work = self.env['work.order']
        domain = [
            ('state','!=','cancelled'),
            ('team_id','=', self.team_id.id),
            ('planned_start', '<', self.booking_end),
            ('planned_end', '>', self.booking_start),
            ]
        conflict = Work.search(domain, limit=1)
        if conflict:
            raise UserError(_('Team is not available during this period, already booked on %s. Please book on another date.') % (conflict.booking_order_reference_id.name or '-'))
        
        raise Warning(_('Team is available for booking'))
    
    @api.multi
    def action_confirm(self):
        for order in self:
            if order.is_booking_order:
                if not (order.team_id and order.booking_start and order.booking_end):
                    raise UserError(_('Booking order requires Team, Booking Start and Booking End.'))
                Work = self.env['work.order']
                domain = [
                    ('state','!=','cancelled'),
                    ('team_id','=', order.team_id.id),
                    ('planned_start', '<', order.booking_end),
                    ('planned_end', '>', order.booking_start),
                ]
                conflict = Work.search(domain, limit=1)
                if conflict:
                    raise UserError(_('Team is not available during this period, already booked on %s. Please book on another date.') % (conflict.booking_order_reference_id.name or '-'))
        res = super(SaleOrderInherit, self).action_confirm()
        for order in self:  
            if order.is_booking_order:
                Work = self.env['work.order']
                vals = {
                    'team_id': order.team_id.id,
                    'team_leader_id': order.team_leader_id.id if order.team_leader_id else order.team_id.team_leader_id.id,
                    'team_members_ids': [(6,0, order.team_members_ids.ids)],
                    'planned_start': order.booking_start,
                    'planned_end': order.booking_end,
                    'booking_order_reference_id': order.id,
                    'state': 'pending',
                }
                wo = Work.create(vals)
        return res
    
    def _compute_work_order_name(self):
        for order in self:
            works = self.env['work.order'].search([
                ('booking_order_reference_id', '=', order.id)
            ])
            if works:
                order.work_order_name = ", ".join(works.mapped('name'))
            else:
                order.work_order_name = "-"

    @api.multi
    def action_view_work_orders(self):
        self.ensure_one()
        action = self.env.ref('booking_order_YOGABPP_08AGUSTUS2025.action_work_order_view').read()[0]
        action['domain'] = [('booking_order_reference_id', '=', self.id)]
        action['context'] = {'default_booking_order_reference_id': self.id}
        return action