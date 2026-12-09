from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies=[('bookings','0002_booking_status')]
    operations=[
        migrations.AddField(model_name='booking',name='admin_note',field=models.TextField(blank=True,verbose_name='Комментарий менеджера')),
        migrations.AddField(model_name='booking',name='customer_note',field=models.TextField(blank=True,verbose_name='Комментарий клиента')),
        migrations.AddField(model_name='booking',name='payment_status',field=models.CharField(choices=[('pending','Ожидает оплаты'),('paid','Оплачено'),('refunded','Возвращено')],default='pending',max_length=20,verbose_name='Оплата')),
        migrations.AddField(model_name='booking',name='updated_at',field=models.DateTimeField(auto_now=True,verbose_name='Изменено')),
        migrations.CreateModel(name='Review',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('rating',models.PositiveSmallIntegerField(choices=[(1,'1'),(2,'2'),(3,'3'),(4,'4'),(5,'5')],verbose_name='Оценка')),('text',models.TextField(blank=True,max_length=1000,verbose_name='Отзыв')),('created_at',models.DateTimeField(auto_now_add=True)),('booking',models.OneToOneField(on_delete=models.deletion.CASCADE,related_name='review',to='bookings.booking')),('car',models.ForeignKey(on_delete=models.deletion.CASCADE,related_name='reviews',to='cars.car')),('user',models.ForeignKey(on_delete=models.deletion.CASCADE,related_name='car_reviews',to='auth.user'))],options={'ordering':['-created_at']}),
        migrations.AddConstraint(model_name='review',constraint=models.UniqueConstraint(fields=('booking',),name='unique_review_per_booking')),
    ]
