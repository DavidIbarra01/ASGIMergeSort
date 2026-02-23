listaPrueba = [3,4,1,0,8,5,7,8,5,4,6,9,7]

def merge_sort(lista):
    if len(lista) > 1:
        left_lista = lista[:len(lista)//2]
        right_lista = lista[len(lista)//2:]
        
        merge_sort(left_lista)
        merge_sort(right_lista)
        
        izquierda = 0
        derecha = 0
        k = 0
        
        while izquierda < len(left_lista) and derecha < len(right_lista):
            if left_lista[izquierda] < right_lista[derecha]:
                lista[k] = left_lista[izquierda]
                izquierda += 1
            else:
                lista[k] = right_lista[derecha]
                derecha += 1
            k += 1

        while izquierda < len(left_lista):
            lista[k] = left_lista[izquierda]
            izquierda += 1
            k += 1

        while derecha < len(right_lista):
            lista[k] = right_lista[derecha]
            derecha += 1
            k += 1

merge_sort(listaPrueba)
print(listaPrueba)