function registrar() {
  const email = document.getElementById("email").value;
  const password = document.getElementById("password").value;
   
console.log("Datos que se enviarán:", email, password); // ← AGREGAR ESTO

  fetch("http://localhost:8000/registro", {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded"
    },
    body: `email=${email}&password=${password}`
  })
  .then(res => res.json())
  .then(data => {
     console.log("Respuesta del servidor:", data); // ← AGREGAR ESTO TAMBIÉN
    if (data.message) {
      document.getElementById("formulario").style.display = "none";
      document.getElementById("buscador").style.display = "block";
    } else {
      document.getElementById("mensaje").innerText = data.error;
    }
  });
}

function buscarPokemon() {
  const nombre = document.getElementById("nombrePokemon").value.toLowerCase();
  fetch(`https://pokeapi.co/api/v2/pokemon/${nombre}`)
    .then(res => res.json())
    .then(data => {
      const tipo = data.types.map(t => t.type.name).join(", ");
      document.getElementById("resultado").innerHTML = `
        <h3>${data.name}</h3>
        <img src="${data.sprites.front_default}" alt="imagen">
        <p>Peso: ${data.weight}</p>
        <p>Tipo: ${tipo}</p>
      `;
    })
    .catch(() => {
      document.getElementById("resultado").innerText = "Pokémon no encontrado.";
    });
}
