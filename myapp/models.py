from django.db import models
class UserP(models.Model):
    fname=models.CharField(max_length=50)
    email=models.CharField(max_length=50, unique=True)
    password=models.CharField(max_length=6)
    phone=models.CharField(max_length=20, null=True, blank=True)
    address=models.CharField(max_length=255, null=True, blank=True)
    right=models.CharField(max_length=25,default='User')
    def __str__(self):
        return self.fname
class AddService(models.Model):
    serName=models.CharField(max_length=50)
    serPrice=models.CharField(max_length=5)
    serCat=models.CharField(max_length=50)
    serDetails=models.CharField(max_length=100)
    serImage=models.ImageField(upload_to='images/',null=True)
    def __str__(self):
        return self.serName
class StaffReg(models.Model):
    staffName=models.CharField(max_length=50)
    staffPhone=models.CharField(max_length=20)
    staffEmail=models.CharField(max_length=50)
    spwd=models.CharField(max_length=6)
    userImage=models.ImageField(upload_to='images/',null=True)
    rights=models.CharField(max_length=20,default='new staff')
    def __str__(self):
        return self.staffEmail

class Appoinment(models.Model):
    appid=models.IntegerField(default=0)
    email=models.CharField(max_length=35,null=True)
    name=models.CharField(max_length=50)
    serName=models.CharField(max_length=50)
    cat=models.CharField(max_length=10)
    phone=models.CharField(max_length=20)
    serDate = models.DateField()
    serTime = models.TimeField()
    num=models.CharField(max_length=5,default=1)
    status=models.CharField(max_length=20,default='Pending')
    def __str__(self):
        return self.serName

class Works(models.Model):
    appid=models.IntegerField()
    stname=models.CharField(max_length=35)
    def __str__(self):
        return self.stname

class Payment(models.Model):
    appointment = models.ForeignKey('Appoinment', on_delete=models.CASCADE)
    payment_id = models.CharField(max_length=100)
    order_id = models.CharField(max_length=100, null=True, blank=True)
    signature = models.CharField(max_length=100, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.payment_id} for {self.appointment}"