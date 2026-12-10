# Modelos e relacionamentos

Esta página descreve os principais modelos identificados na aplicação. Os relacionamentos abaixo refletem a estrutura atual do código.

## Entidades principais

- **Usuario:** usuário de autenticação, com tipo `ADMIN` ou `MOTORISTA` e indicador de permissão para gerenciar administradores.
- **Motorista:** dados cadastrais e funcionais do motorista, associado a um usuário.
- **Veiculo:** dados de identificação, características, quilometragem, capacidade e situação do veículo.
- **Rota:** nome, origem, destino, duração e motoristas associados.
- **Solicitacao:** solicitação criada por um motorista, com título, descrição, data e situação de atendimento.
- **Manutencao:** registro de manutenção vinculado a um veículo, com descrição, data, gasto e situação de atendimento.
- **Gasto:** registro financeiro com setor, título, descrição, data e valor. A associação a veículo não é obrigatória.
- **Viagem:** modelo existente no código, mas sem módulo operacional na interface.

## Relacionamentos

| Origem | Relação | Destino | Observação |
|---|---|---|---|
| Usuario | 1:1 | Motorista | O motorista está associado a uma conta de usuário. |
| Motorista | N:N | Veiculo | Um motorista pode estar associado a vários veículos e um veículo a vários motoristas. |
| Motorista | N:N | Rota | Uma rota pode ter vários motoristas e um motorista pode estar em várias rotas. |
| Motorista | 1:N | Solicitacao | Cada solicitação pertence a um motorista. |
| Veiculo | 1:N | Manutencao | Cada manutenção está vinculada a um veículo. |
| Veiculo | 1:N | Gasto | O gasto pode estar associado a um veículo, mas essa associação não é obrigatória. |
| Motorista | 1:N | Viagem | Relação prevista no modelo, ainda sem fluxo operacional na interface. |
| Rota | 1:N | Viagem | Relação prevista no modelo, ainda sem fluxo operacional na interface. |
| Veiculo | 1:N | Viagem | Relação prevista no modelo, ainda sem fluxo operacional na interface. |

## Regras importantes

- A associação entre motoristas e veículos é consultada nos detalhes do veículo.
- Não existe associação direta entre gastos e motoristas.
- O status do veículo é alterado manualmente durante a edição do cadastro.
- Os estados disponíveis do veículo são `FUNCIONANDO`, `QUEBRADO` e `CONSERTO`.
- As solicitações e manutenções são inicialmente registradas como não atendidas.
- Os relacionamentos de Viagem estão preparados no modelo, mas não devem ser descritos como funcionalidades disponíveis ao usuário.


## Comportamento na exclusão de registros

Os relacionamentos também definem como o sistema trata a exclusão de registros:

- A exclusão de um motorista remove sua conta de usuário associada.
- A exclusão de um veículo remove os registros de manutenção vinculados a ele.
- Os relacionamentos do modelo Viagem utilizam proteção contra exclusão (`PROTECT`). Assim, registros relacionados não podem ser excluídos enquanto houver viagens vinculadas.