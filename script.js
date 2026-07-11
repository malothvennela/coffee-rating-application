const coffeeList = document.getElementById("coffeeList");

async function loadCoffees() {
  const response = await fetch("/api/coffees");
  const coffees = await response.json();

  coffeeList.innerHTML = "";

  coffees.forEach((coffee) => {
    const card = document.createElement("article");
    card.className = "coffee-card";
    card.innerHTML = `
      <h2>${coffee.name}</h2>
      <p class="description">${coffee.description}</p>
      <div class="vote-row">
        <span class="votes">${coffee.votes} votes</span>
        <button type="button" data-id="${coffee.id}">Vote</button>
      </div>
    `;

    card.querySelector("button").addEventListener("click", () => voteCoffee(coffee.id));
    coffeeList.appendChild(card);
  });
}

async function voteCoffee(coffeeId) {
  await fetch(`/api/coffees/${coffeeId}/vote`, {
    method: "POST"
  });

  await loadCoffees();
}

loadCoffees();
