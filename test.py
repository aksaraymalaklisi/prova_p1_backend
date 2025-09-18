from domain.category import Category

c1 = Category(name="Drama")
c2 = Category(name="Ação", description="Filmes de Ação")
c3 = Category(name="Comédia", description="Filmes de Cómedia", is_active=False)

print(c1)
print(c2)
print(c3) # Desativado

c3.activate()
print(f'Ativar: {c3}')

c3.deactivate()
print(f'Desativar: {c3}')

# Erro (nome vazio): c4 = Category(name="")
# Erro (limite de caracteres): c4 = Category(name="a"*257)
# Erro (nome deve ser string): c4 = Category(name=4) 

"""
Drama |  (True)
Ação | Filmes de Ação (True)
Comédia | Filmes de Cómedia (False)
Ativar: Comédia | Filmes de Cómedia (True)
Desativar: Comédia | Filmes de Cómedia (False)
"""