// Function that counts frequency of each item in an array
function transform(data) {
    const result = {};

    data.forEach(item => {
        if (result[item]) {
            result[item]++;
        } else {
            result[item] = 1;
        }
    });

    return result;
}