from odoo import _, api, fields, models
from odoo.exceptions import UserError, Warning

class WorkOrder(models.Model):
    _name = "work.order"

    state = fields.Selection([
         ('pending', 'Pending'),
         ('in_progress', 'In Progress'),
         ('done', 'Done'),
         ('cancelled', 'Cancelled')
         ])   
    
    name = fields.Char('WO Number', readonly=True, copy=False)
    planned_start = fields.Datetime("Planned Start", required=True)
    planned_end = fields.Datetime("Planned End", required=True)
    date_start = fields.Datetime("Date Start", readonly=True)
    date_end = fields.Datetime("Date End", readonly=True)
    notes = fields.Text("Notes")

    booking_order_reference_id = fields.Many2one('sale.order', readonly=True)
    team_id = fields.Many2one('service.team', string="Team", required=True)
    team_leader_id = fields.Many2one('res.users', string="Team Leader", required=True)
    team_members_ids = fields.Many2many('res.users', 'work_order_user_rel','work_id','user_id','Team Members')
    
    @api.model
    def create(self, vals): 
        if not vals.get('name'):
            seq = self.env['ir.sequence'].next_by_code('work.order') or '/'
            vals['name'] = seq
        return super(WorkOrder, self).create(vals)  
    
    @api.multi
    def action_start_work(self):
        for rec in self:
            rec.write({'state':'in_progress', 'date_start': fields.Datetime.now()})
    
    @api.multi
    def action_end_work(self):
        for rec in self:
            rec.write({'state':'done', 'date_end': fields.Datetime.now()})

    @api.multi
    def action_reset(self):
        for rec in self:
            rec.write({'state':'pending', 'date_start': False, 'date_end': False})
    
    @api.multi
    def action_cancel(self):
        return {
            'name': _('Reason for cancellation'),
            'type': 'ir.actions.act_window',
            'res_model': 'work.order.cancel.wizard',
            'view_mode': 'form',
            'view_id': self.env.ref('booking_order_YOGABPP_08AGUSTUS2025.view_work_order_cancel_wizard').id,
            'target': 'new',
            'context': {'default_work_order_id': self.id}
        }
    
    def action_print_wo(self):
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'booking_order_YOGABPP_08AGUSTUS2025.report_work_order',
            'datas': {
                'ids': self.ids,        
            },
        }



class WorkOrderCancelWizard(models.TransientModel):
    _name = 'work.order.cancel.wizard'
    _description = 'Work Order Cancel Reason Wizard'

    work_order_id = fields.Many2one('work.order', 'Work Order', required=True, readonly=True)
    reason = fields.Text('Reason', required=True)

    @api.multi
    def action_confirm_cancel(self):     
        self.ensure_one()
        wo = self.work_order_id
        if not wo:
            raise UserError(_('Work Order not found'))
        note = wo.notes or ''
        note = (note + '\n\n' if note else '') + 'Cancellation reason: %s' % self.reason
        wo.write({'state':'cancelled', 'notes': note})
        return {'type':'ir.actions.act_window_close'}