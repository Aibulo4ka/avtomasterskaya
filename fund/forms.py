from django import forms


class OrderStatusForm(forms.Form):
    zakaz_id = forms.IntegerField(
        label='ID заказа',
        min_value=1,
    )


class MechanicRevenueForm(forms.Form):
    mekh_id = forms.IntegerField(
        label='Табельный номер механика',
        min_value=1,
    )
    start_date = forms.DateField(
        label='Начало периода',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    end_date = forms.DateField(
        label='Конец периода',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )


class CloseOrderForm(forms.Form):
    zakaz_id = forms.IntegerField(
        label='ID заказа',
        min_value=1,
    )
    close_date = forms.DateField(
        label='Дата закрытия',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
