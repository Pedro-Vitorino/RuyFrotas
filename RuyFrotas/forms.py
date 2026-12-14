from django import forms
from django.forms import inlineformset_factory
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordChangeForm
from datetime import timedelta

from .models import (
    Usuario,
    Motorista,
    Veiculo,
    Rota,
    Solicitacao,
    Manutencao,
    Gasto,
    Viagem
)


Usuario = get_user_model()


# =========================
# USUÁRIO
# =========================


class FormsUsuario(forms.ModelForm):

    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput,
        required=False
    )

    password_confirm = forms.CharField(
        label='Confirmar senha',
        widget=forms.PasswordInput,
        required=False
    )

    class Meta:
        model = Usuario
        fields = [
            'username',
            'email',
            'password',
            'password_confirm',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.fields['password'].required = False
            self.fields['password_confirm'].required = False
        else:
            self.fields['password'].required = True
            self.fields['password_confirm'].required = True

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password and password != password_confirm:
            self.add_error(
                'password_confirm',
                'As senhas não coincidem.'
            )

        if password and not password_confirm:
            self.add_error(
                'password_confirm',
                'Confirme a nova senha.'
            )

        return cleaned_data

    def save(self, commit=True):
        usuario = super().save(commit=False)

        password = self.cleaned_data.get('password')

        if password:
            usuario.set_password(password)

        if not usuario.pk:
            usuario.tipo = 'MOTORISTA'

        if commit:
            usuario.save()

        return usuario
    
# =========================
# ADMINISTRADOR
# =========================
class FormsAdministrador(forms.ModelForm):

    pode_gerenciar_administradores = forms.BooleanField(
        label='Administrador principal',
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )

    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Digite a senha'
        }),
        required=True
    )

    password_confirm = forms.CharField(
        label='Confirmar senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirme a senha'
        }),
        required=True
    )

    class Meta:
        model = Usuario
        fields = [
            'username',
            'email',
        ]

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nome de usuário'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'E-mail'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password and password != password_confirm:
            self.add_error(
                'password_confirm',
                'As senhas não coincidem.'
            )

        return cleaned_data

    def save(self, commit=True):
        usuario = super().save(commit=False)

        usuario.set_password(self.cleaned_data['password'])
        usuario.tipo = 'ADMIN'
        usuario.is_staff = False
        usuario.is_superuser = False

        usuario.pode_gerenciar_administradores = (
            self.cleaned_data['pode_gerenciar_administradores']
        )

        if commit:
            usuario.save()

        return usuario


# =========================
# MOTORISTA
# =========================


class MotoristaFormBase(forms.ModelForm):
    cpf = forms.CharField(
        max_length=14,
        label='CPF',
        widget=forms.TextInput(attrs={
            'placeholder': '000.000.000-00',
            'maxlength': '14',
            'inputmode': 'numeric',
            'data-cpf': 'true',
        })
    )

    class Meta:
        model = Motorista
        exclude = ['usuario']
        widgets = {
            'cpf': forms.TextInput(attrs={
                'placeholder': '000.000.000-00',
                'maxlength': '14',
                'inputmode': 'numeric',
                'data-cpf': 'true',
            }),
            'ingresso': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),
             'cel': forms.TextInput(attrs={
            'placeholder': '(84) 99999-9999',
            'maxlength': '15',
            'inputmode': 'numeric',
            'data-cel': 'true',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['cpf'].widget.attrs.update({
            'placeholder': '000.000.000-00',
            'maxlength': '14',
            'inputmode': 'numeric',
            'data-cpf': 'true',
        })

        for campo in self.fields.values():
            if isinstance(campo.widget, forms.Select):
                campo.widget.attrs['class'] = 'form-select'
            else:
                campo.widget.attrs['class'] = 'form-control'

    
    
    def clean_cpf(self):
        cpf = ''.join(filter(str.isdigit, self.cleaned_data['cpf']))

        if len(cpf) != 11:
            raise forms.ValidationError(
                'O CPF deve possuir 11 dígitos.'
            )

        if cpf == cpf[0] * 11:
            raise forms.ValidationError(
                'Informe um CPF válido.'
            )

        numeros = [int(digito) for digito in cpf]

        # Primeiro dígito verificador
        soma = sum(
            numeros[i] * (10 - i)
            for i in range(9)
        )

        resto = (soma * 10) % 11
        primeiro_digito = 0 if resto == 10 else resto

        if primeiro_digito != numeros[9]:
            raise forms.ValidationError(
                'CPF inválido. Verifique os números digitados.'
            )

        # Segundo dígito verificador
        soma = sum(
            numeros[i] * (11 - i)
            for i in range(10)
        )

        resto = (soma * 10) % 11
        segundo_digito = 0 if resto == 10 else resto

        if segundo_digito != numeros[10]:
            raise forms.ValidationError(
                'CPF inválido. Verifique os números digitados.'
            )

        return cpf


    def clean_cel(self):
        cel = self.cleaned_data['cel']
        cel = ''.join(filter(str.isdigit, cel))

        if len(cel) not in (10, 11):
            raise forms.ValidationError(
                'Informe um telefone com DDD e número válido.'
            )

        return cel

    
    def clean_num_cnh(self):
        cnh = ''.join(
            filter(str.isdigit, self.cleaned_data['num_cnh'])
        )

        if len(cnh) != 11:
            raise forms.ValidationError(
                'O número da CNH deve possuir 11 dígitos.'
            )

        if cnh == cnh[0] * 11:
            raise forms.ValidationError(
                'Informe um número de CNH válido.'
            )

        numeros = [int(digito) for digito in cnh]

        # Primeiro dígito verificador
        soma = sum(
            numeros[i] * (9 - i)
            for i in range(9)
        )

        primeiro = soma % 11

        if primeiro == 10:
            primeiro = 0

        # Segundo dígito verificador
        soma = sum(
            numeros[i] * (i + 1)
            for i in range(9)
        )

        segundo = soma % 11

        if segundo == 10:
            segundo = 0

        if primeiro != numeros[9] or segundo != numeros[10]:
            raise forms.ValidationError(
                'Número de CNH inválido. Verifique os números digitados.'
            )

        return cnh



class FormsMotorista(MotoristaFormBase):
    pass


class FormsMotoristaAdmin(MotoristaFormBase):
    pass


MotoristaFormSet = inlineformset_factory(
    Usuario,
    Motorista,
    form=FormsMotorista,
    extra=1,
    max_num=1,
    can_delete=False
)


class FormsSolicitacaoMotorista(forms.ModelForm):
    class Meta:
        model = Solicitacao
        fields = ['titulo', 'descricao']


class FormsSolicitacaoAdmin(forms.ModelForm):
    class Meta:
        model = Solicitacao
        fields = ['titulo', 'descricao', 'motorista']

        widgets = {
            'motorista': forms.Select(attrs={
                'class': 'form-select'
            })
        }

        labels = {
            'motorista': 'Motorista associado (opcional)'
        }

# =========================
# MINHA CONTA
# =========================

class FormsMinhaConta(forms.ModelForm):

    class Meta:
        model = Usuario
        fields = ['username', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].label = 'Usuário'
        self.fields['email'].label = 'E-mail'


class FormsAlterarSenha(PasswordChangeForm):

    old_password = forms.CharField(
        label='Senha atual',
        widget=forms.PasswordInput
    )

    new_password1 = forms.CharField(
        label='Nova senha',
        widget=forms.PasswordInput
    )

    new_password2 = forms.CharField(
        label='Confirmar nova senha',
        widget=forms.PasswordInput
    )


# =========================
# VEÍCULO
# =========================




class FormsVeiculo(forms.ModelForm):

    class Meta:
        model = Veiculo
        fields = "__all__"

        widgets = {
            "motoristas": forms.CheckboxSelectMultiple(),
            "observacao": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Informações adicionais sobre o veículo..."
            }),
        }


# =========================
# ROTA
# =========================


class FormsRota(forms.ModelForm):

    horas = forms.IntegerField(
        min_value=0,
        max_value=999,
        initial=0,
        required=True,
        label="Horas",
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "placeholder": "00",
            "min": 0,
            "max": 999
        })
    )

    minutos = forms.IntegerField(
        min_value=0,
        max_value=59,
        initial=0,
        required=True,
        label="Minutos",
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "placeholder": "00",
            "min": 0,
            "max": 59
        })
    )

    class Meta:
        model = Rota
        fields = [
            "nome",
            "motoristas",
            "origem",
            "destino"
        ]

        widgets = {
            "motoristas": forms.CheckboxSelectMultiple()
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            duracao = self.instance.duracao or timedelta()

            total_horas = duracao.days * 24 + duracao.seconds // 3600
            total_minutos = (duracao.seconds % 3600) // 60

            self.fields["horas"].initial = total_horas
            self.fields["minutos"].initial = total_minutos

    def save(self, commit=True):
        rota = super().save(commit=False)

        horas = self.cleaned_data["horas"]
        minutos = self.cleaned_data["minutos"]

        rota.duracao = timedelta(hours=horas, minutes=minutos)

        if commit:
            rota.save()
            self.save_m2m()

        return rota

# =========================
# SOLICITAÇÃO
# =========================

class FormsSolicitacao(forms.ModelForm):

    class Meta:
        model = Solicitacao
        fields = "__all__"


# =========================
# MANUTENÇÃO
# =========================

class FormsManutencao(forms.ModelForm):

    class Meta:
        model = Manutencao
        fields = "__all__"


# =========================
# GASTO
# =========================


class FormsGasto(forms.ModelForm):

    class Meta:
        model = Gasto
        fields = "__all__"


# =========================
# VIAGEM
# =========================

class FormsViagem(forms.ModelForm):

    class Meta:
        model = Viagem
        fields = "__all__"