from odoo import models, fields
from odoo.exceptions import UserError

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    repair_list_id = fields.Many2one(
        'repair.list', 
        string='Repair List Template',
        help="Pilih template untuk memuat baris penawaran secara otomatis."
    )

    def action_load_repair_list(self):
        self.ensure_one()
        
        # Error Handling
        if not self.repair_list_id:
            raise UserError("Silakan pilih Repair List Template terlebih dahulu.")

        if any(line.parent_task_tag for line in self.repair_list_id.line_ids) and not self.project_id:
            raise UserError("Template ini memerlukan Parent Task, jadi Anda harus memilih Project terlebih dahulu.")

        # Persiapan
        SOLine = self.env['sale.order.line']
        Task = self.env['project.task']
        lines_to_create = []
        missing_tags = []

        # Loop melalui template
        for line in self.repair_list_id.line_ids:
            if not line.product_id:
                raise UserError(f"Produk untuk baris '{line.name}' di template belum ter-generate. Silakan simpan ulang template tersebut.")

            parent_task_id = False
            if self.project_id and line.parent_task_tag:
                parent_task = Task.search([
                    ('project_id', '=', self.project_id.id),
                    ('name', '=', line.parent_task_tag)
                ], limit=1)
                
                if parent_task:
                    parent_task_id = parent_task.id
                else:
                    missing_tags.append(line.parent_task_tag)

            # Siapkan data untuk baris SO baru
            lines_to_create.append({
                'order_id': self.id,
                'product_id': line.product_id.id,
                'name': line.name,
                'price_unit': line.price_unit,
                'product_uom_qty': line.quantity,
                'product_uom': line.uom_id.id,
                'parent_task_id': parent_task_id, # Field dari sales_project_extension
            })

        # Buat semua baris SO sekaligus (lebih efisien)
        if lines_to_create:
            SOLine.create(lines_to_create)

        # Tampilkan peringatan jika ada tag yang tidak ditemukan
        if missing_tags:
            unique_missing_tags = list(set(missing_tags))
            raise UserError(
                "Baris berhasil dimuat, tetapi beberapa Parent Task tidak ditemukan di project ini:\n\n- " + 
                "\n- ".join(unique_missing_tags)
            )
        
        return True