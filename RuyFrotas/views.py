from django.shortcuts import render, get_object_or_404,redirect
from .models import Motorista, Veiculo, Rota, Solicitacao, Manutencao,Gasto, Viagem
from django.contrib import messages
from .forms import FormsGasto, FormsManutencao, FormsMotorista, FormsSolicitacaoMotorista, FormsRota, FormsSolicitacao, FormsUsuario, FormsVeiculo, FormsViagem,  MotoristaFormSet, FormsMotoristaAdmin, FormsMinhaConta, FormsAlterarSenha, FormsAdministrador, FormsSolicitacaoAdmin

from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib.auth import authenticate, login, logout
from .models import Usuario
from django.db import transaction

from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone

from functools import wraps

from django.http import JsonResponse
from django.template.loader import render_to_string

@login_required
@login_required
def index(request):
    if request.user.tipo != 'ADMIN':
        return render(request, "RuyFrotas/index.html")

    # Totais gerais
    total_veiculos = Veiculo.objects.count()
    total_motoristas = Motorista.objects.count()

    total_manutencoes = Manutencao.objects.filter(
        atendida=False
    ).count()

    total_solicitacoes = Solicitacao.objects.filter(
        atendida=False
    ).count()

    # Veículos por situação
    veiculos_manutencao = Veiculo.objects.filter(
        status='CONSERTO'
    ).count()

    veiculos_quebrados = Veiculo.objects.filter(
        status='QUEBRADO'
    ).count()

    # Últimas manutenções pendentes
    manutencoes = Manutencao.objects.filter(
        atendida=False
    ).select_related('veiculo').order_by('-data')[:5]

    # Solicitações pendentes e recentes
    solicitacoes = Solicitacao.objects.select_related(
        'motorista'
    ).order_by('atendida', '-data')[:5]

    # Veículos quebrados
    lista_quebrados = Veiculo.objects.filter(
        status='QUEBRADO'
    )[:5]

    # Motoristas atualmente em viagem
    viagens_ativas = Viagem.objects.filter(
        data_saida__isnull=False,
        data_chegada__isnull=True
    ).select_related(
        'motorista', 'veiculo', 'rota'
    )[:5]

    total_viagens_ativas = Viagem.objects.filter(
        data_saida__isnull=False,
        data_chegada__isnull=True
    ).count()

    # Gráfico: gastos dos últimos seis meses
    hoje = timezone.localdate()
    primeiro_dia = hoje.replace(day=1)

    meses = []
    ano = primeiro_dia.year
    mes = primeiro_dia.month

    for _ in range(6):
        meses.insert(0, f'{ano}-{mes:02d}')

        mes -= 1
        if mes == 0:
            mes = 12
            ano -= 1

    gastos_por_mes = Gasto.objects.annotate(
        mes_gasto=TruncMonth('data')
    ).values(
        'mes_gasto'
    ).annotate(
        total=Sum('valor')
    ).order_by('mes_gasto')

    valores_gastos = {
        item['mes_gasto'].strftime('%Y-%m'): float(item['total'] or 0)
        for item in gastos_por_mes
        if item['mes_gasto']
    }

    grafico_labels = [
        f'{mes[5:7]}/{mes[:4]}' for mes in meses
    ]

    grafico_valores = [
        valores_gastos.get(mes, 0) for mes in meses
    ]

    contexto = {
        'total_veiculos': total_veiculos,
        'total_motoristas': total_motoristas,
        'total_manutencoes': total_manutencoes,
        'total_solicitacoes': total_solicitacoes,
        'veiculos_manutencao': veiculos_manutencao,
        'veiculos_quebrados': veiculos_quebrados,
        'manutencoes': manutencoes,
        'solicitacoes': solicitacoes,
        'lista_quebrados': lista_quebrados,
        'viagens_ativas': viagens_ativas,
        'total_viagens_ativas': total_viagens_ativas,
        'grafico_labels': grafico_labels,
        'grafico_valores': grafico_valores,
    }

    return render(request, "RuyFrotas/index.html", contexto)


## DECORATOR DOS ADMINISTRADORES E SUPER-ADMINISTRADORES
def admin_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if request.user.tipo != 'ADMIN':
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return wrapper



def super_admin_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if (
            request.user.tipo != 'ADMIN'
            or not request.user.pode_gerenciar_administradores
        ):
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return wrapper

## USUÁRIOS
@login_required
def minha_conta(request):

    usuario = request.user

    if request.method == 'POST':

        form = FormsMinhaConta(
            request.POST,
            instance=usuario
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Dados da conta atualizados com sucesso!'
            )

            return redirect('minha_conta')

    else:

        form = FormsMinhaConta(
            instance=usuario
        )

    return render(
        request,
        'RuyFrotas/minha_conta.html',
        {
            'form': form,
        }
    )
@login_required
def alterar_senha(request):

    if request.method == 'POST':

        form = FormsAlterarSenha(
            request.user,
            request.POST
        )

        if form.is_valid():

            usuario = form.save()

            login(
                request,
                usuario
            )

            messages.success(
                request,
                'Senha alterada com sucesso!'
            )

            return redirect('minha_conta')

    else:

        form = FormsAlterarSenha(
            request.user
        )

    return render(
        request,
        'RuyFrotas/alterar_senha.html',
        {
            'form': form,
        }
    )

## CADASTRO ADMIN
@super_admin_required
def cadastrar_administrador(request):

    if request.method == 'POST':
        form = FormsAdministrador(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Administrador cadastrado com sucesso!'
            )

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True})

            return redirect('administradores')

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            html = render_to_string(
                'RuyFrotas/partials/form_administrador.html',
                {'form': form},
                request=request
            )

            return JsonResponse({
                'success': False,
                'html': html
            })

    else:
        form = FormsAdministrador()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render(
            request,
            'RuyFrotas/partials/form_administrador.html',
            {'form': form}
        )

    return render(
        request,
        'RuyFrotas/cadastro_administrador.html',
        {'form': form}
    )

## CADASTRO 

@admin_required
@transaction.atomic
def cadastrar_motorista(request):

    if request.method == 'POST':
        usuario_form = FormsUsuario(request.POST)

        motorista_formset = MotoristaFormSet(
            request.POST,
            request.FILES
        )

        if usuario_form.is_valid() and motorista_formset.is_valid():
            usuario = usuario_form.save()

            motorista_formset.instance = usuario
            motorista_formset.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Motorista cadastrado com sucesso!'
                })

            messages.success(
                request,
                'Motorista cadastrado com sucesso!'
            )

            return redirect('motoristas')

    else:
        usuario_form = FormsUsuario()
        motorista_formset = MotoristaFormSet()

    contexto = {
        'usuario_form': usuario_form,
        'motorista_formset': motorista_formset,
        'edicao': False,
        'form_action': request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':

        if request.method == 'POST':
            html = render_to_string(
                'RuyFrotas/partials/form_motorista.html',
                contexto,
                request=request
            )

            return JsonResponse({
                'success': False,
                'html': html
            })

        return render(
            request,
            'RuyFrotas/partials/form_motorista.html',
            contexto
        )

    return render(
        request,
        'RuyFrotas/cadastro_motorista.html',
        contexto
    )

    
## LOGIN E LOGOUT
def login_usuario(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:
            login(request, usuario)
            return redirect('index')

        messages.error(
            request,
            'Usuário ou senha inválidos.'
        )

    return render(request, 'RuyFrotas/login.html')

def logout_usuario(request):
    logout(request)
    return redirect('login')

##ADMINISTRADORES

from django.core.paginator import Paginator

@super_admin_required
def administradores(request):

    lista_administradores = Usuario.objects.filter(
        tipo='ADMIN'
    ).order_by('-pode_gerenciar_administradores', 'username')

    paginator = Paginator(lista_administradores, 10)
    pagina = request.GET.get('page')
    administradores = paginator.get_page(pagina)

    context = {
        'administradores': administradores
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render(
            request,
            'RuyFrotas/partials/lista_administradores.html',
            context
        )

    return render(
        request,
        'RuyFrotas/administradores.html',
        context
    )

## VEÍCULOS

@admin_required
def veiculos(request):
    lista_veiculos = Veiculo.objects.all().order_by('id')

    paginator = Paginator(lista_veiculos, 10)
    pagina = request.GET.get('page')
    veiculos = paginator.get_page(pagina)

    context = {
        "veiculos": veiculos,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/lista_veiculos.html",
            context
        )

    return render(request, "RuyFrotas/veiculos.html", context)



@admin_required
def novo_veiculo(request):
    if request.method == "POST":
        form = FormsVeiculo(request.POST, request.FILES)

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Veículo cadastrado com sucesso!'
                })

            messages.success(request, 'Veículo cadastrado com sucesso!')
            return redirect("veiculos")

    else:
        form = FormsVeiculo()

    context = {
        "form": form,
        "edicao": False,
        "form_action": request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.method == 'POST':
            html = render_to_string(
                'RuyFrotas/partials/form_veiculo.html',
                context,
                request=request
            )
            return JsonResponse({
                'success': False,
                'html': html
            })

        return render(
            request,
            'RuyFrotas/partials/form_veiculo.html',
            context
        )

    return render(request, "RuyFrotas/veiculo_editar.html", context)

@admin_required
def ver_veiculos(request, id_veiculo):
    context = {
        "veiculo": get_object_or_404(Veiculo, id=id_veiculo),
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/detalhe_veiculo.html",
            context
        )

    return render(request, "RuyFrotas/veiculo_ver.html", context)

@admin_required
def editar_veiculos(request, id_veiculo):
    veiculo = get_object_or_404(Veiculo, id=id_veiculo)

    if request.method == "POST":
        form = FormsVeiculo(request.POST, request.FILES, instance=veiculo)

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Veículo editado com sucesso!'
                })

            messages.success(request, 'Veículo editado com sucesso!')
            return redirect("veiculos")

    else:
        form = FormsVeiculo(instance=veiculo)

    context = {
        "form": form,
        "veiculo": veiculo,
        "edicao": True,
        "form_action": request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.method == "POST":
            html = render_to_string(
                'RuyFrotas/partials/form_veiculo.html',
                context,
                request=request
            )
            return JsonResponse({
                'success': False,
                'html': html
            })

        return render(
            request,
            'RuyFrotas/partials/form_veiculo.html',
            context
        )

    return render(request, "RuyFrotas/veiculo_editar.html", context)

@admin_required
def remover_veiculos(request, id_veiculo):
    if request.method == "POST":
        veiculo = get_object_or_404(Veiculo, id=id_veiculo)
        veiculo.delete()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Veículo removido com sucesso!'
            })

        messages.success(request, 'Veículo removido com sucesso!')
        return redirect("veiculos")

    return redirect("veiculos")


## MOTORISTAS

@admin_required
def motoristas(request):
    lista_motoristas = Motorista.objects.all().order_by('id')

    paginator = Paginator(lista_motoristas, 10)
    pagina = request.GET.get('page')
    motoristas = paginator.get_page(pagina)

    contexto = {
        "motoristas": motoristas
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            'RuyFrotas/partials/lista_motoristas.html',
            contexto
        )

    return render(
        request,
        "RuyFrotas/motoristas.html",
        contexto
    )

@admin_required
@transaction.atomic
def editar_motoristas(request, id_motorista):

    motorista = get_object_or_404(
        Motorista,
        id=id_motorista
    )

    if request.method == 'POST':

        form = FormsMotoristaAdmin(
            request.POST,
            request.FILES,
            instance=motorista
        )

        if form.is_valid():

            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Motorista editado com sucesso!'
                })

            messages.success(
                request,
                'Motorista editado com sucesso!'
            )

            return redirect('motoristas')

    else:

        form = FormsMotoristaAdmin(
            instance=motorista
        )

    contexto = {
        'form': form,
        'motorista': motorista,
        'edicao': True,
        'form_action': request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':

        if request.method == 'POST':
            html = render_to_string(
                'RuyFrotas/partials/form_motorista.html',
                contexto,
                request=request
            )

            return JsonResponse({
                'success': False,
                'html': html
            })

        return render(
            request,
            'RuyFrotas/partials/form_motorista.html',
            contexto
        )

    return render(
        request,
        'RuyFrotas/motorista_editar.html',
        contexto
    )



@admin_required
@transaction.atomic
def remover_motoristas(request, id_motorista):

    motorista = get_object_or_404(
        Motorista,
        id=id_motorista
    )

    usuario = motorista.usuario

    motorista.delete()
    usuario.delete()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': 'Motorista removido com sucesso!'
        })

    messages.success(
        request,
        'Motorista removido com sucesso!'
    )

    return redirect('motoristas')



@admin_required
def ver_motoristas(request, id_motorista):
    context = {
        "motorista": get_object_or_404(Motorista, id=id_motorista),
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/detalhe_motorista.html",
            context
        )

    return render(request, "RuyFrotas/motorista_ver.html", context)

## ROTAS
@admin_required
def rotas(request):
    lista_rotas = Rota.objects.all().order_by('id')

    paginator = Paginator(lista_rotas, 10)
    pagina = request.GET.get('page')
    rotas = paginator.get_page(pagina)

    context = {
        "rotas": rotas,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/lista_rotas.html",
            context
        )

    return render(request, "RuyFrotas/rotas.html", context)

@admin_required
def nova_rota(request):
    if request.method == "POST":
        form = FormsRota(request.POST)

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Rota cadastrada com sucesso!'
                })

            messages.success(request, 'Rota cadastrada com sucesso!')
            return redirect("rotas")

    else:
        form = FormsRota()

    context = {
        "form": form,
        "edicao": False,
        "form_action": request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.method == "POST":
            html = render_to_string(
                "RuyFrotas/partials/form_rota.html",
                context,
                request=request
            )
            return JsonResponse({
                'success': False,
                'html': html
            })

        return render(
            request,
            "RuyFrotas/partials/form_rota.html",
            context
        )

    return render(request, "RuyFrotas/rotas_editar.html", context)

@admin_required
def ver_rotas(request, id_rotas):
    context = {
        "rota": get_object_or_404(Rota, id=id_rotas),
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/detalhe_rota.html",
            context
        )

    return render(request, "RuyFrotas/rota_ver.html", context)

@admin_required
def remover_rotas(request, id_rotas):
    if request.method == "POST":
        rota = get_object_or_404(Rota, id=id_rotas)
        rota.delete()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Rota removida com sucesso!'
            })

        messages.success(request, 'Rota removida com sucesso!')
        return redirect("rotas")

    return redirect("rotas")


@admin_required
def editar_rotas(request, id_rotas):
    rota = get_object_or_404(Rota, id=id_rotas)

    if request.method == "POST":
        form = FormsRota(request.POST, instance=rota)

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Rota editada com sucesso!'
                })

            messages.success(request, 'Rota editada com sucesso!')
            return redirect("rotas")

    else:
        form = FormsRota(instance=rota)

    context = {
        "form": form,
        "rota": rota,
        "edicao": True,
        "form_action": request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.method == "POST":
            html = render_to_string(
                "RuyFrotas/partials/form_rota.html",
                context,
                request=request
            )
            return JsonResponse({
                'success': False,
                'html': html
            })

        return render(
            request,
            "RuyFrotas/partials/form_rota.html",
            context
        )

    return render(request, "RuyFrotas/rotas_editar.html", context)
## SOLICITAÇÕES

@admin_required
def solicitacoes(request):
    lista_solicitacoes = Solicitacao.objects.select_related(
        'motorista'
    ).all().order_by('-data')

    paginator = Paginator(lista_solicitacoes, 10)
    pagina = request.GET.get('page')
    solicitacoes = paginator.get_page(pagina)

    context = {
        "solicitacoes": solicitacoes,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/lista_solicitacoes.html",
            context
        )

    return render(
        request,
        "RuyFrotas/solicitacoes.html",
        context
    )


@admin_required
def alternar_solicitacao(request, id):
    solicitacao = get_object_or_404(Solicitacao, id=id)

    if request.method == "POST":
        acao = request.POST.get('acao')

        if acao == 'atender':
            solicitacao.atendida = True

        elif acao == 'reabrir':
            solicitacao.atendida = False

        else:
            return redirect("solicitacoes")

        solicitacao.save(update_fields=['atendida'])

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True})

    return redirect("solicitacoes")

@login_required
def nova_solicitacao(request):
    if request.user.tipo == 'MOTORISTA':
        form_class = FormsSolicitacaoMotorista
        motorista = request.user.motorista
    elif request.user.tipo == 'ADMIN':
        form_class = FormsSolicitacaoAdmin
        motorista = None
    else:
        raise PermissionDenied

    if request.method == "POST":
        form = form_class(request.POST)

        if form.is_valid():
            solicitacao = form.save(commit=False)

            if motorista:
                solicitacao.motorista = motorista

            solicitacao.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Solicitação cadastrada com sucesso!'
                })

            messages.success(request, 'Solicitação cadastrada com sucesso!')

            if request.user.tipo == 'ADMIN':
                return redirect("solicitacoes")

            return redirect("minhas_solicitacoes")

    else:
        form = form_class()

    context = {
        "form": form,
        "edicao": False,
        "form_action": request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/form_solicitacao.html",
            context
        )

    return render(
        request,
        "RuyFrotas/solicitacao_editar.html",
        context
    )


@login_required
def minhas_solicitacoes(request):
    if request.user.tipo != 'MOTORISTA':
        raise PermissionDenied

    motorista = request.user.motorista

    solicitacoes = Solicitacao.objects.filter(
        motorista=motorista
    ).order_by('-data')

    return render(
        request,
        "RuyFrotas/minhas_solicitacoes.html",
        {"solicitacoes": solicitacoes}
    )

@admin_required
def ver_solicitacao(request, id_solicitacao):
    context = {
        "solicitacao": get_object_or_404(
            Solicitacao,
            id=id_solicitacao
        ),
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/detalhe_solicitacao.html",
            context
        )

    return render(
        request,
        "RuyFrotas/solicitacao_ver.html",
        context
    )



@admin_required
def remover_solicitacao(request, id_solicitacao):
    if request.method == "POST":
        solicitacao = get_object_or_404(Solicitacao, id=id_solicitacao)
        solicitacao.delete()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Solicitação removida com sucesso!'
            })

        messages.success(request, 'Solicitação removida com sucesso!')
        return redirect("solicitacoes")

    return redirect("solicitacoes")




@admin_required
def editar_solicitacao(request, id_solicitacao):
    solicitacao = get_object_or_404(Solicitacao, id=id_solicitacao)

    if request.method == "POST":
        form = FormsSolicitacaoAdmin(
            request.POST,
            instance=solicitacao
        )

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Solicitação editada com sucesso!'
                })

            messages.success(request, 'Solicitação editada com sucesso!')
            return redirect("solicitacoes")

    else:
        form = FormsSolicitacaoAdmin(instance=solicitacao)

    context = {
        "form": form,
        "solicitacao": solicitacao,
        "edicao": True,
        "form_action": request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.method == "POST":
            html = render_to_string(
                "RuyFrotas/partials/form_solicitacao.html",
                context,
                request=request
            )

            return JsonResponse({
                'success': False,
                'html': html
            })

        return render(
            request,
            "RuyFrotas/partials/form_solicitacao.html",
            context
        )

    return render(
        request,
        "RuyFrotas/solicitacao_editar.html",
        context
    )

## MANUTENÇÕES
@admin_required
def manutencoes(request):
    lista_manutencoes = Manutencao.objects.all().order_by('id')

    paginator = Paginator(lista_manutencoes, 10)
    pagina = request.GET.get('page')
    manutencoes = paginator.get_page(pagina)

    context = {
        "manutencoes": manutencoes,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, "RuyFrotas/partials/lista_manutencoes.html", context)

    return render(request, "RuyFrotas/manutencoes.html", context)

@admin_required
def alternar_manutencao(request, id):
    manutencao = get_object_or_404(Manutencao, id=id)

    if request.method == "POST":
        manutencao.atendida = not manutencao.atendida
        manutencao.save(update_fields=['atendida'])

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True})

    return redirect('manutencoes')

@admin_required
def nova_manutencao(request):
    if request.method == "POST":
        form = FormsManutencao(request.POST, request.FILES)

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Manutenção cadastrada com sucesso!'
                })

            messages.success(request, 'Manutenção cadastrada com sucesso!')
            return redirect('manutencoes')

    else:
        form = FormsManutencao()

    context = {
        "form": form,
        "form_action": request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return render(
                request,
                "RuyFrotas/partials/form_manutencao.html",
                context
            )
    
    return render(
            request,
            "RuyFrotas/manutencao_editar.html",
            context
        )
    
@admin_required
def ver_manutencoes(request, id_manutencao):
    context = {
        "manutencao": get_object_or_404(
            Manutencao,
            id=id_manutencao
        ),
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/detalhe_manutencao.html",
            context
        )

    return render(
        request,
        "RuyFrotas/manutencao_ver.html",
        context
    )

@admin_required

def remover_manutencoes(request, id_manutencao):
    if request.method == "POST":
        manutencao = get_object_or_404(Manutencao, id=id_manutencao)
        manutencao.delete()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Manutenção removida com sucesso!'
            })

        messages.success(request, 'Manutenção removida com sucesso!')
        return redirect("mantuencoes")

    return redirect("manutencoes")


@admin_required
def editar_manutencao(request, id_manutencao):
    manutencao = get_object_or_404(Manutencao, id=id_manutencao)

    if request.method == "POST":
        form = FormsManutencao(
            request.POST,
            request.FILES,
            instance=manutencao
        )

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Manutenção editada com sucesso!'
                })

            messages.success(request, 'Manutenção editada com sucesso!')
            return redirect('manutencoes')

    else:
        form = FormsManutencao(instance=manutencao)

    context = {
        "form": form,
        "form_action": request.path,
        "manutencao": manutencao,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return render(
                    request,
                    "RuyFrotas/partials/form_manutencao.html",
                    context
                )
        
    return render(
                request,
                "RuyFrotas/manutencao_editar.html",
                context
            )

## GASTOS
## GASTOS

@admin_required
def gastos(request):
    lista_gastos = Gasto.objects.all().order_by('id')

    paginator = Paginator(lista_gastos, 10)
    pagina = request.GET.get('page')
    gastos = paginator.get_page(pagina)

    context = {
        "gastos": gastos,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/lista_gastos.html",
            context
        )

    return render(request, "RuyFrotas/gastos.html", context)


@admin_required
def novo_gasto(request):
    if request.method == "POST":
        form = FormsGasto(request.POST, request.FILES)

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Gasto cadastrado com sucesso!'
                })

            messages.success(request, 'Gasto cadastrado com sucesso!')
            return redirect('gastos')

    else:
        form = FormsGasto()

    context = {
        "form": form,
        "form_action": request.path,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/form_gasto.html",
            context
        )

    return render(
        request,
        "RuyFrotas/gasto_editar.html",
        context
    )


@admin_required
def editar_gastos(request, id_gastos):
    gasto = get_object_or_404(Gasto, id=id_gastos)

    if request.method == "POST":
        form = FormsGasto(
            request.POST,
            request.FILES,
            instance=gasto
        )

        if form.is_valid():
            form.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': 'Gasto editado com sucesso!'
                })

            messages.success(request, 'Gasto editado com sucesso!')
            return redirect('gastos')

    else:
        form = FormsGasto(instance=gasto)

    context = {
        "form": form,
        "form_action": request.path,
        "gasto": gasto,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/form_gasto.html",
            context
        )

    return render(
        request,
        "RuyFrotas/gasto_editar.html",
        context
    )


@admin_required
def ver_gastos(request, id_gastos):
    context = {
        "gasto": get_object_or_404(Gasto, id=id_gastos),
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(
            request,
            "RuyFrotas/partials/detalhe_gasto.html",
            context
        )

    return render(request, "RuyFrotas/gasto_ver.html", context)


@admin_required
def remover_gastos(request, id_gastos):
    if request.method == "POST":
        gasto = get_object_or_404(Gasto, id=id_gastos)
        gasto.delete()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Gasto removido com sucesso!'
            })

        messages.success(request, 'Gasto removido com sucesso!')
        return redirect('gastos')

    return redirect('gastos')

