from django.db import models

class Experience(models.Model):
    company = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)

    @property
    def position(self):
        return self.role

    def __str__(self):
        return f"{self.role} at {self.company}"
