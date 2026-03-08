# TODO: Fix Customer Service Deletion Issue

## Tasks
- [ ] Modify delete_service_view in services/views.py to check appointment status and payment status
- [ ] Prevent deletion if appointment is completed or has paid invoice
- [ ] Add logging to deletion_log.txt for blocked deletion attempts
- [ ] Test the changes

## Details
- Check if appointment.status == 'Completed' or if related Invoice.payment_status == 'Paid'
- If blocked, log to deletion_log.txt with timestamp, user, appointment details
- Show error message to user
- Allow deletion only if not completed/paid
