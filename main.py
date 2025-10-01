from domain.category import Category

def main():
    print('--- Criando categoria ---')
    cat = Category(name='Filmes', description='Categoria para filmes')
    print('Categoria:', cat)
    print('\nEventos após criação:')
    for e in cat.events:
        print(' ', e)

    print('\n--- Serializando para dict ---')
    data = cat.to_dict()
    print(data)

    print('\n--- Reconstruindo a partir do dict ---')
    cat2 = Category.from_dict(data)
    print('Categoria reconstruída:', cat2)
    print('São equivalentes (to_dict):', cat.to_dict() == cat2.to_dict())
    print('\nEventos na reconstrução (deve estar vazio):', cat2.events)

    print('\n--- Atualizando categoria ---')
    cat.update(name='Filmes & Séries', description='Filmes e séries de todos os gêneros')
    for e in cat.events:
        print(' ', e)

    print('\n--- Desativando/Ativando ---')
    cat.deactivate()
    cat.activate()
    print('\nEventos finais:')
    for e in cat.events:
        print(' ', e)

if __name__ == '__main__':
    main()
