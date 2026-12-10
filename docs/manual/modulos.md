# Módulos administrativos

Esta página apresenta o funcionamento dos módulos disponíveis para os administradores do RuyFrotas.

## Veículos

O administrador pode cadastrar, consultar, editar e excluir veículos.

O cadastro reúne informações como identificação, placa, marca, ano, cor, combustível, câmbio, quilometragem, capacidade, observações, fotografia e motoristas associados.

O status do veículo é alterado manualmente durante a edição do cadastro. Os estados disponíveis são:

- Funcionando;
- Quebrado;
- Em conserto.

A integração automática entre os registros de manutenção e o status do veículo está prevista para o futuro e ainda não foi implementada.

## Motoristas

O administrador pode cadastrar, consultar, editar e excluir motoristas.

O cadastro reúne informações da conta de acesso e os dados cadastrais do motorista. Ao cadastrar um motorista, o sistema também cria sua respectiva conta de usuário.

A associação entre motoristas e veículos pode ser consultada nos detalhes de cada veículo.

## Rotas

O administrador pode cadastrar, consultar, editar e excluir rotas.

Os dados incluem nome, origem, destino, duração em horas e minutos e motoristas associados.

Uma rota pode estar associada a vários motoristas, assim como um motorista pode estar associado a várias rotas.

## Solicitações

Os motoristas podem cadastrar suas próprias solicitações, que são apresentadas automaticamente na tabela de solicitações do administrador.

O administrador pode consultar, cadastrar, editar, excluir e alterar a situação de atendimento das solicitações.

Quando o administrador atualiza a situação de uma solicitação, o motorista pode consultar o novo estado na área **Minhas Solicitações**.

## Manutenções

O administrador pode cadastrar, consultar, editar e excluir manutenções vinculadas a veículos.

Uma manutenção é cadastrada inicialmente como pendente. Após a conclusão do serviço, o administrador pode alterar manualmente sua situação para atendida.

O status do veículo não é atualizado automaticamente em decorrência da situação da manutenção.

## Gastos

O administrador pode cadastrar, consultar, editar e excluir gastos.

Cada registro contém setor, título, descrição, data e valor.

A associação a um veículo é opcional. Não existe associação direta entre gastos e motoristas. Os motoristas associados a determinado veículo podem ser consultados nos detalhes desse veículo.

## Funcionalidades ainda não disponíveis

### Viagens

O código do sistema contém os modelos e formulários relacionados às viagens, mas o módulo ainda não possui interface operacional. Portanto, não é possível realizar o gerenciamento de viagens pela aplicação.

### Notificações

O sistema não possui notificações operacionais implementadas. Os elementos visuais de notificações presentes no layout são ilustrativos e não representam um mecanismo funcional de comunicação.

### Recuperação de senha

As telas de recuperação e redefinição de senha estão disponíveis, mas o envio de e-mails ainda não foi configurado. Por isso, a recuperação de senha por e-mail não está operacional.