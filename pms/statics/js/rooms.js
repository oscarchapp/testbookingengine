var roomsFilterUsed = false

$(document).ready(function(){
    // Init all rooms cards, rooms const is in html file
    createRoomsCards(rooms)
})

// Switching rooms cards list by type selected
$("#roomsSelectFilter").on("change", function () {
    let valueSelected = ($(this).val() == "0") ? undefined : $(this).val()
    $.ajax({
        url: window.location.pathname,
        type: "POST",
        headers: {
            'X-CSRFToken': $('meta[name="csrf-token"]').attr("content")
        },
        data: {"roomType": valueSelected},
        success: function(dataResponse){
            createRoomsCards(dataResponse)
        }, 
        error: function(dataResponse){
            alert(dataResponse.responseJSON.msg)
        }
    })
    // adds "Todas" option only one time
    if (!roomsFilterUsed) {
        $(this).prepend(new Option("Todas", "0"))
        roomsFilterUsed = true
        // deletes init default option selected
        $('#roomsSelectFilter option[value=""]').remove()
    }
})

/**
 * 
 * @param {Array} rooms - Objects array of rooms, each object have id, name and room_type__name.
 */
function createRoomsCards(rooms){
    $("#roomsCardsDiv").empty()
    for (let room of rooms){
        roomCard =  `<div class="col-12 col-lg-6 mt-3">
                        <div class="card hover-card rounded">
                            <div class="card-body">
                                <div class="row">
                                    <div class="col-12">
                                        <h4 class="m-0">${room.name} (${room.room_type__name})</h4>
                                    </div>
                                    <div class="col-12 mt-3">
                                        <a href="/room/${room.id}" class="btn btn-sm btn-primary">Ver detalles</a>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>`
        $("#roomsCardsDiv").append(roomCard)
    }
    // hidden room filter option selected
    $("#roomsSelectFilter").find(":hidden").prop("hidden", false)
    $("#roomsSelectFilter").find(":selected").prop("hidden", true)
}